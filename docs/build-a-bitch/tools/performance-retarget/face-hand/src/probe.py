#!/usr/bin/env python3
"""probe.py — vertex-level geometry probe on the posed Adri rig (v2 redo).

Runs the harness copy in probe_www/ (the live capture keeps www/ untouched)
and measures, per posed frame, from the actual skinned vertices:
  - tongue protrusion below the lower lip (head frame, IOD units)
  - tongue verts interpenetrating the lip volume (Y-Z convex-hull test in
    head frame) -> COLLISION-PENDING candidates
  - teeth exposure: fraction of teeth verts projecting into the mouth
    aperture band (between inner-lip edges in NDC)

Modes:
  sweep   : tongueOut response curve (jaw held at pull-median opening)
  frames  : probe a list of frames from a render_data file
Usage:
  python3 probe.py sweep  <probe_www> <render_data.json> <out.json>
  python3 probe.py frames <probe_www> <render_data.json> <frames.json> <out.json>
"""
import http.server, json, os, socketserver, sys, threading
import numpy as np

SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8997
WS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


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
    pg = b.new_page(viewport={'width': 540, 'height': 960})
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


def metrics(verts, m):
    em, R, iod = head_frame(m)
    T = to_head(verts['tongue'], em, R)
    LL = to_head(verts['lipLowerAll'], em, R)
    LU = to_head(verts['lipUpperAll'], em, R)
    out = {'iod_m': iod}
    # tongue protrusion below the lower lip: tongue verts at or in front of
    # the lower-lip centroid plane (so the in-mouth tongue body doesn't count)
    z_gate = float(np.median(LL[:, 2])) - 0.05 * iod
    front = T[T[:, 2] >= z_gate]
    if len(front):
        ext = (LL[:, 1].min() - front[:, 1].min()) / iod
    else:
        ext = 0.0
    out['tongue_ext_below_iod'] = round(max(float(ext), 0.0), 4)
    out['tongue_front_n'] = int(len(front))
    # interpenetration: tongue verts strictly inside the lip Y-Z hull
    from scipy.spatial import ConvexHull
    pen = {}
    for nm, L in [('lower', LL), ('upper', LU)]:
        try:
            hull = ConvexHull(L[:, [1, 2]])
            eq = hull.equations  # [A, b]: A.p + b <= 0 inside
            vals = T[:, [1, 2]] @ eq[:, :2].T + eq[:, 2]
            inside = (vals < -0.0015).all(axis=1)
            pen[nm] = int(inside.sum())
        except Exception:
            pen[nm] = -1
    out['tongue_pen_lower'] = pen['lower']
    out['tongue_pen_upper'] = pen['upper']
    # 3D near-contact: tongue verts within 2 mm of any lip vert (the solve has
    # no tongue->lip collision response, so contact = unhandled intersection)
    from scipy.spatial import cKDTree
    Traw = np.array(verts['tongue']).reshape(-1, 3)
    for nm, Lraw in [('lower', verts['lipLowerAll']), ('upper', verts['lipUpperAll'])]:
        L = np.array(Lraw).reshape(-1, 3)
        d, _ = cKDTree(L).query(Traw)
        out[f'tongue_contact2mm_{nm}'] = int((d < 0.002).sum())
        out[f'tongue_mindist_{nm}_mm'] = round(float(d.min()) * 1000, 2)
    return out


def teeth_metrics(ndc):
    """ndc: {set: [[x,y,viewZ],...]} — aperture band from inner-lip verts."""
    def arr(k):
        return np.array(ndc[k]).reshape(-1, 3)
    up, lo = arr('lipUpperIn'), arr('lipLowerIn')
    res = {}
    if not len(up) or not len(lo):
        return res
    xmin = max(up[:, 0].min(), lo[:, 0].min())
    xmax = min(up[:, 0].max(), lo[:, 0].max())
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
            top = min(c['u'] for c in near)
            bot = max(c['l'] for c in near)
            if bot - 0.004 <= y <= top + 0.004:
                exp += 1
        res[name + '_exposed'] = round(exp / len(T), 4)
        res[name + '_n'] = int(len(T))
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


def setup(pg, data):
    sets = json.load(open(os.path.join(WS, 'track', 'vert_sets_byprim.json')))
    n = pg.evaluate('(s)=>window.__probeInit(s)', sets)
    if data.get('cfg'):
        pg.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
    pg.evaluate('()=>{window.__noRender=true;}')
    return n


def main():
    from playwright.sync_api import sync_playwright
    mode = sys.argv[1]
    www = os.path.abspath(sys.argv[2])
    data = json.load(open(os.path.abspath(sys.argv[3])))
    _outs = [os.path.abspath(a) for a in sys.argv[4:]]
    sys.argv[4:] = _outs
    serve(www)
    with sync_playwright() as p:
        b, pg = open_page(p)
        nm = setup(pg, data)
        print('skinned meshes:', nm, flush=True)
        if mode == 'sweep':
            out_path = os.path.abspath(sys.argv[4])
            frames = data['frames']
            pull = [f for f in frames if 186 <= f['i'] <= 359]
            jaw_med = float(np.median([f['ch'].get('jawOpen', 0) for f in pull]))
            rows = []
            for tv in [0.0, 0.25, 0.5, 0.75, 1.0]:
                d = {'ch': {'jawOpen': jaw_med, 'tongueOut': tv}, 'head': [0, 0, 0], 'arm': None}
                pg.evaluate('(d)=>window.__applyFrame(d)', d)
                m = pg.evaluate('()=>window.__measure()')
                verts = pg.evaluate('()=>window.__probeVerts()')
                r = metrics(verts, m)
                r['tongueOut'] = tv
                r['jawOpen_ch'] = jaw_med
                rows.append(r)
                print('sweep', tv, r, flush=True)
            json.dump({'jawOpen_ch_pull_median': jaw_med, 'rows': rows}, open(out_path, 'w'), indent=1)
        elif mode == 'frames':
            want = json.load(open(os.path.abspath(sys.argv[4])))
            out_path = os.path.abspath(sys.argv[5])
            frames = {f['i']: f for f in data['frames']}
            res = {}
            if os.path.exists(out_path):
                res = json.load(open(out_path))
            todo = [i for i in want if str(i) not in res]
            done = 0
            for i in todo:
                if done and done % 40 == 0:
                    b.close()
                    b, pg = open_page(p)
                    setup(pg, data)
                pg.evaluate('(d)=>window.__applyFrame(d)', frames[i])
                m = pg.evaluate('()=>window.__measure()')
                verts = pg.evaluate('()=>window.__probeVerts()')
                ndc = pg.evaluate(NDC_JS)
                r = metrics(verts, m)
                r.update(teeth_metrics(ndc))
                r['tongueOut_ch'] = frames[i]['ch'].get('tongueOut', 0)
                r['jawOpen_ch'] = frames[i]['ch'].get('jawOpen', 0)
                res[str(i)] = r
                done += 1
                json.dump(res, open(out_path, 'w'), indent=1)
                print('frame', i, r, flush=True)
        b.close()


if __name__ == '__main__':
    main()
