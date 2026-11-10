#!/usr/bin/env python3
"""measure_physics.py — vertex-level measurements for the mouth/tongue
physics pass, on the posed rig (upgraded harness copy), reusing probe.py's
metrics (tongue protrusion, lip-hull penetration, 2 mm contact patch, teeth
exposure) and adding:

  chin_palm   : chin-set <-> palmHand-set min distance (mm), contact patch
                (chin verts within 1 mm of palm), palm-normal alignment
  tongue_shape: tip centroid in head frame (x = lateral, IOD), chain bend
                angles between tongue01..04 bone positions, tip height
                relative to the lower-lip sheet (drape clearance, mm)
  cheek       : cheekR patch centroid offset from its rest-frame position
  lip_sheet   : lipLowMid bone Y in head frame (lower-lip descent, mm)

Usage:
  python3 measure_physics.py <www_dir> <sets.json> <render_data.json> \
      <frames.json> <out.json>
Resumable: frames already in out.json are skipped; results saved per frame.
"""
import http.server, json, os, socketserver, sys, threading
import numpy as np
from scipy.spatial import cKDTree, ConvexHull

SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8996

BONEPOS_JS = """
(names) => { const o = {}; for (const n of names) { const b = bones[n]; if (!b) { o[n] = null; continue; }
  const v = new THREE.Vector3(); b.getWorldPosition(v); o[n] = [+v.x.toFixed(5), +v.y.toFixed(5), +v.z.toFixed(5)]; } return o; }
"""
BONES = ['tongue01', 'tongue02', 'tongue03', 'tongue04', 'chin', 'lipLowerMiddle',
         'lipUpperMiddle', 'lipCornerR', 'lipCornerL', 'DEF-handR', 'lowerJaw']


def serve(www):
    os.chdir(www)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), Quiet)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def open_page(p):
    b = p.chromium.launch(executable_path=SHELL, headless=True,
                          args=['--no-sandbox', '--disable-dev-shm-usage',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 270, 'height': 480})
    pg.set_default_timeout(90000)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('window.__ready===true', timeout=300000)
    err = pg.evaluate('window.__err')
    if err:
        raise RuntimeError('harness error: ' + err)
    return b, pg


def head_frame(m):
    eL, eR = np.array(m['eyeL']), np.array(m['eyeR'])
    em = (eL + eR) / 2
    X = eL - eR
    iod = float(np.linalg.norm(X))
    X = X / iod
    up = em - np.array(m['lipLow'])
    Y = up - X * np.dot(up, X)
    Y = Y / np.linalg.norm(Y)
    Z = np.cross(X, Y)
    return em, np.stack([X, Y, Z], axis=1), iod


def to_head(P, em, R):
    return (np.array(P).reshape(-1, 3) - em) @ R


def base_metrics(verts, m):
    """probe.py metrics(), verbatim logic."""
    em, R, iod = head_frame(m)
    T = to_head(verts['tongue'], em, R)
    LL = to_head(verts['lipLowerAll'], em, R)
    LU = to_head(verts['lipUpperAll'], em, R)
    out = {'iod_m': iod}
    z_gate = float(np.median(LL[:, 2])) - 0.05 * iod
    front = T[T[:, 2] >= z_gate]
    ext = (LL[:, 1].min() - front[:, 1].min()) / iod if len(front) else 0.0
    out['tongue_ext_below_iod'] = round(max(float(ext), 0.0), 4)
    out['tongue_front_n'] = int(len(front))
    pen = {}
    for nm, L in [('lower', LL), ('upper', LU)]:
        try:
            hull = ConvexHull(L[:, [1, 2]])
            eq = hull.equations
            vals = T[:, [1, 2]] @ eq[:, :2].T + eq[:, 2]
            pen[nm] = int((vals < -0.0015).all(axis=1).sum())
        except Exception:
            pen[nm] = -1
    out['tongue_pen_lower'] = pen['lower']
    out['tongue_pen_upper'] = pen['upper']
    Traw = np.array(verts['tongue']).reshape(-1, 3)
    for nm, Lraw in [('lower', verts['lipLowerAll']), ('upper', verts['lipUpperAll'])]:
        L = np.array(Lraw).reshape(-1, 3)
        d, _ = cKDTree(L).query(Traw)
        out[f'tongue_contact2mm_{nm}'] = int((d < 0.002).sum())
        out[f'tongue_mindist_{nm}_mm'] = round(float(d.min()) * 1000, 2)
    return out, (em, R, iod, T, LL, LU)


def physics_metrics(verts, m, bones_pos, hf):
    em, R, iod, T, LL, LU = hf
    out = {}
    # --- chin-palm seating ---
    if 'chin' in verts and 'palmHand' in verts:
        C = np.array(verts['chin']).reshape(-1, 3)
        P = np.array(verts['palmHand']).reshape(-1, 3)
        d, _ = cKDTree(P).query(C)
        out['chin_palm_mindist_mm'] = round(float(d.min()) * 1000, 2)
        out['chin_palm_p10_mm'] = round(float(np.percentile(d, 10)) * 1000, 2)
        out['chin_palm_contact1mm'] = int((d < 0.001).sum())
        out['chin_n'] = int(len(C))
    # --- tongue shape ---
    if all(bones_pos.get(n) for n in ('tongue01', 'tongue02', 'tongue03', 'tongue04')):
        chain = np.array([to_head([bones_pos[n]], em, R)[0]
                          for n in ('tongue01', 'tongue02', 'tongue03', 'tongue04')])
        segs = np.diff(chain, axis=0)
        angs = []
        for a, bvec in zip(segs[:-1], segs[1:]):
            c = np.dot(a, bvec) / (np.linalg.norm(a) * np.linalg.norm(bvec) + 1e-12)
            angs.append(float(np.degrees(np.arccos(np.clip(c, -1, 1)))))
        out['tongue_bend_deg'] = [round(a, 2) for a in angs]
        out['tongue_bend_total_deg'] = round(float(sum(angs)), 2)
        z_gate = float(np.median(LL[:, 2])) - 0.05 * iod
        front = T[T[:, 2] >= z_gate]
        if len(front):
            tip = front[front[:, 2] > np.percentile(front[:, 2], 75)]
            cen = tip.mean(axis=0)
            out['tongue_tip_x_iod'] = round(float(cen[0] / iod), 4)
            out['tongue_tip_y_iod'] = round(float(cen[1] / iod), 4)
            out['tongue_tip_z_iod'] = round(float(cen[2] / iod), 4)
            # drape clearance: tongue underside (front verts' min Y per Z bin)
            # vs lower-lip top edge (max Y per Z bin): negative = overlap
            zb = np.linspace(-0.02, 0.16, 19)
            gaps = []
            for k in range(len(zb) - 1):
                tf = front[(front[:, 2] >= zb[k]) & (front[:, 2] < zb[k + 1])]
                lf = LL[(LL[:, 2] >= zb[k]) & (LL[:, 2] < zb[k + 1])]
                if len(tf) and len(lf):
                    gaps.append(float(tf[:, 1].min() - lf[:, 1].max()))
            if gaps:
                out['drape_gap_min_mm'] = round(min(gaps) * 1000, 2)
                out['drape_gap_med_mm'] = round(float(np.median(gaps)) * 1000, 2)
    # --- lower-lip sheet descent (head frame Y of lipLowMid) ---
    if bones_pos.get('lipLowerMiddle'):
        out['liplow_y_iod'] = round(float(to_head([bones_pos['lipLowerMiddle']], em, R)[0][1] / iod), 4)
    return out


def teeth_metrics(ndc):
    def arr(k):
        return np.array(ndc[k]).reshape(-1, 3)
    up, lo = arr('lipUpperIn'), arr('lipLowerIn')
    res = {}
    if not len(up) or not len(lo):
        return res
    xmin, xmax = max(up[:, 0].min(), lo[:, 0].min()), min(up[:, 0].max(), lo[:, 0].max())
    bins = {}
    for P, kind in [(up, 'u'), (lo, 'l')]:
        for x, y, z in P:
            b = round(float(x), 2)
            cur = bins.setdefault(b, {})
            if kind == 'u':
                cur['u'] = min(cur.get('u', 9), float(y))
            else:
                cur['l'] = max(cur.get('l', -9), float(y))
    for name in ['upperTeeth', 'lowerTeeth']:
        T = arr(name)
        if not len(T):
            res[name + '_exposed'] = None
            continue
        exp = 0
        for x, y, z in T:
            if x < xmin - 0.02 or x > xmax + 0.02:
                continue
            b = round(float(x), 2)
            near = [bins[k] for k in bins if abs(k - b) <= 0.03 and 'u' in bins[k] and 'l' in bins[k]]
            if not near:
                continue
            top, bot = min(c['u'] for c in near), max(c['l'] for c in near)
            if bot - 0.004 <= y <= top + 0.004:
                exp += 1
        res[name + '_exposed'] = round(exp / len(T), 4)
    band = [bins[k]['u'] - bins[k]['l'] for k in bins if 'u' in bins[k] and 'l' in bins[k]]
    res['aperture_band_ndc_med'] = round(float(np.median(band)), 4) if band else None
    return res


NDC_JS = """
() => {
  const sets = window.__probeSets, out = {};
  const meshes = window.__skinnedMeshes;
  const cache = {};
  function meshPos(mi){
    if (cache[mi]) return cache[mi];
    const m = meshes[mi], bm = m.skeleton.boneMatrices, pos = m.geometry.attributes.position,
          si = m.geometry.attributes.skinIndex, sw = m.geometry.attributes.skinWeight;
    const arr = new Float32Array(pos.count*3); const tmp = new THREE.Vector3(), acc = new THREE.Vector3(), M = new THREE.Matrix4();
    for (let i=0;i<pos.count;i++){
      acc.set(0,0,0);
      for (let k=0;k<4;k++){ const w = sw.array[i*4+k]; if(!w) continue; const bi = si.array[i*4+k];
        M.fromArray(bm, bi*16); tmp.fromBufferAttribute(pos,i).applyMatrix4(M); acc.addScaledVector(tmp,w); }
      acc.applyMatrix4(m.matrixWorld);
      arr[i*3]=acc.x; arr[i*3+1]=acc.y; arr[i*3+2]=acc.z;
    }
    cache[mi]=arr; return arr;
  }
  camera.updateMatrixWorld();
  const v = new THREE.Vector3();
  for (const name of ['upperTeeth','lowerTeeth','lipUpperIn','lipLowerIn']){
    const o = [];
    for (const mi in sets[name]){ const arr = meshPos(+mi);
      for (const vi of sets[name][mi]){ v.set(arr[vi*3],arr[vi*3+1],arr[vi*3+2]);
        const mv = v.clone().applyMatrix4(camera.matrixWorldInverse);
        v.project(camera);
        o.push(+v.x.toFixed(4), +v.y.toFixed(4), +(-mv.z).toFixed(4)); } }
    out[name] = o;
  }
  return out;
}
"""


def main():
    from playwright.sync_api import sync_playwright
    www, sets_p, data_p, frames_p, out_p = sys.argv[1:6]
    www, sets_p, data_p, frames_p, out_p = map(os.path.abspath, (www, sets_p, data_p, frames_p, out_p))
    data = json.load(open(data_p))
    want = json.load(open(frames_p))
    res = {}
    if os.path.exists(out_p):
        res = json.load(open(out_p))
    frames = {f['i']: f for f in data['frames']}
    serve(www)
    with sync_playwright() as p:
        b, pg = open_page(p)
        sets = json.load(open(sets_p))
        pg.evaluate('(s)=>window.__probeInit(s)', sets)
        if data.get('cfg'):
            pg.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
        pg.evaluate('()=>{window.__noRender=true;}')
        done = 0
        for i in want:
            if str(i) in res:
                continue
            try:
                pg.evaluate('(d)=>window.__applyFrame(d)', frames[i])
            except Exception as e:
                print('apply fail', i, str(e)[:100], flush=True)
                b.close()
                b, pg = open_page(p)
                pg.evaluate('(s)=>window.__probeInit(s)', sets)
                if data.get('cfg'):
                    pg.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
                pg.evaluate('()=>{window.__noRender=true;}')
                pg.evaluate('(d)=>window.__applyFrame(d)', frames[i])
            m = pg.evaluate('()=>window.__measure()')
            verts = pg.evaluate('()=>window.__probeVerts()')
            bp = pg.evaluate(BONEPOS_JS, BONES)
            ndc = pg.evaluate(NDC_JS)
            r, hf = base_metrics(verts, m)
            r.update(physics_metrics(verts, m, bp, hf))
            r.update(teeth_metrics(ndc))
            r['tongueOut_ch'] = frames[i]['ch'].get('tongueOut', 0)
            r['jawOpen_ch'] = frames[i]['ch'].get('jawOpen', 0)
            res[str(i)] = r
            done += 1
            json.dump(res, open(out_p, 'w'), indent=1)
            print('frame', i, 'pen_lo', r['tongue_pen_lower'], 'ext', r['tongue_ext_below_iod'],
                  'chin_mm', r.get('chin_palm_mindist_mm'), 'tipx', r.get('tongue_tip_x_iod'), flush=True)
            if done % 40 == 0:
                b.close()
                b, pg = open_page(p)
                pg.evaluate('(s)=>window.__probeInit(s)', sets)
                if data.get('cfg'):
                    pg.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
                pg.evaluate('()=>{window.__noRender=true;}')
        b.close()
    print('MEASURE_PHYSICS DONE', len(res))


if __name__ == '__main__':
    main()
