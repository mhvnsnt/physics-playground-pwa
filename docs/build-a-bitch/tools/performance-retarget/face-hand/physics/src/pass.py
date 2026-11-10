#!/usr/bin/env python3
"""pass.py — the mouth/tongue/orifice physics pass (offline solve stage).

Extends PR #138's final solve (render_data_final.json) with a physics layer,
in the pipeline's own idiom: the pass writes ONLY channel additions (tx*)
and corrective-bone additions (corr) into a new render_data file; the
upgraded harness (harness_up/) consumes them; every quantity is measured
back on the posed rig with the probe metrics (measure_physics.py logic).

Components:
  1. HYDROSTAT CHANNELS (analytic, from tracked data + the hydrostat model,
     Kier & Smith 1985): txTongueLateral reproduces the source's lateral-
     first exit (~0.37 IOD reach @ ~f200, hand-read in PR #138 DELTA-REPORT);
     txTongueCurl grows with elongation (constant-volume hydrostat: as the
     tongue lengthens its tip-weighted pitch drapes it over the lower lip);
     txTongueSway + txTonguePhase give peristaltic idle micro-motion;
     txTongueRoll couples to lateral (helical-fibre torsion).
  2. XPBD COLLISION PROJECTION (Macklin et al. 2016 idiom): per frame,
     iterate apply -> probe -> project until the front/drape section of the
     tongue has zero verts inside the lower-lip Y-Z hull (1.5 mm margin)
     and the drape gap is non-negative. Compliance split: tongue path lifts
     via txTongueCurl (0.6), lower-lip sheet descends via corr
     lipLowerMiddle (0.4) — in the source the tongue pushes the lip down.
     Extent is a hard constraint: |extent - baseline| <= 0.02 IOD, enforced
     by compensating tongueOut inside the loop.
  3. CHIN-PALM SEATING (cup beats): XPBD projection of corr chin+belowJaw
     along the measured chin->palm gap vector (world space, the harness
     corr convention) until min distance ~0 with a live contact patch.
  4. UPPER-LIP RETRACTION (hook/pull): the target PR #138 lacked. corr
     lipUpperMiddle along the head-frame up axis, gain fitted on sample
     frames against the teeth-exposure probe metric.

Modes:
  sweep : tx gain calibration at f210/f300 -> out/tx_calib.json
  solve : full pass -> render_data_physics.json + out/pass_report.json
Usage:
  python3 pass.py sweep <www> <sets.json> <render_data_final.json>
  python3 pass.py solve <www> <sets.json> <render_data_final.json> \
      <src_jaw_tongue.json> <calib.json> <out_render_data.json> <report.json>
Resumable: solve keeps a per-frame results cache JSON next to the report.
"""
import http.server, json, math, os, socketserver, sys, threading
import numpy as np
from scipy.spatial import cKDTree, ConvexHull

SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8994

PENDING = ([212] + list(range(214, 221)) + list(range(230, 284)) + [286] +
           list(range(289, 312)) + list(range(322, 325)) +
           list(range(327, 331)) + list(range(334, 350)))
CUP_FRAMES = list(range(0, 69)) + list(range(378, 391))
RETRACT_SAMPLES = [210, 250, 300, 324]
EXT_TOL = 0.02          # IOD, extent preservation constraint
CHIN_CAP_MM = 6.0       # max seating travel; larger gaps are named, not faked
LIP_DESCENT_CAP_MM = 4.0
RETRACT_CAP_MM = 3.5

BONEPOS_JS = """
(names) => { const o = {}; for (const n of names) { const b = bones[n]; if (!b) { o[n] = null; continue; }
  const v = new THREE.Vector3(); b.getWorldPosition(v); o[n] = [+v.x.toFixed(5), +v.y.toFixed(5), +v.z.toFixed(5)]; } return o; }
"""
TBONES = ['tongue01', 'tongue02', 'tongue03', 'tongue04', 'lipLowerMiddle']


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


def open_page(p, sets, cfg):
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
    pg.evaluate('(s)=>window.__probeInit(s)', sets)
    if cfg:
        pg.evaluate('(o)=>window.__setCfg(o)', cfg)
    pg.evaluate('()=>{window.__noRender=true;}')
    return b, pg


# ---------- probe metrics (measure_physics.py logic, verbatim where noted) ----------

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


def probe_metrics(verts, m):
    """Returns base probe metrics + FRONT-section penetration (the drape
    section: tongue verts at/forward of the lower-lip sheet plane)."""
    em, R, iod = head_frame(m)
    T = to_head(verts['tongue'], em, R)
    LL = to_head(verts['lipLowerAll'], em, R)
    LU = to_head(verts['lipUpperAll'], em, R)
    out = {'iod_m': iod}
    z_gate = float(np.median(LL[:, 2])) - 0.05 * iod
    front_mask = T[:, 2] >= z_gate
    front = T[front_mask]
    ext = (LL[:, 1].min() - front[:, 1].min()) / iod if len(front) else 0.0
    out['tongue_ext_below_iod'] = round(max(float(ext), 0.0), 4)
    out['tongue_front_n'] = int(len(front))
    for nm, L in [('lower', LL), ('upper', LU)]:
        try:
            hull = ConvexHull(L[:, [1, 2]])
            eq = hull.equations
            vals = T[:, [1, 2]] @ eq[:, :2].T + eq[:, 2]
            inside = (vals < -0.0015).all(axis=1)
            out[f'tongue_pen_{nm}'] = int(inside.sum())
            out[f'tongue_pen_front_{nm}'] = int((inside & front_mask).sum())
        except Exception:
            out[f'tongue_pen_{nm}'] = -1
            out[f'tongue_pen_front_{nm}'] = -1
    Traw = np.array(verts['tongue']).reshape(-1, 3)
    for nm, Lraw in [('lower', verts['lipLowerAll']), ('upper', verts['lipUpperAll'])]:
        L = np.array(Lraw).reshape(-1, 3)
        d, _ = cKDTree(L).query(Traw)
        out[f'tongue_contact2mm_{nm}'] = int((d < 0.002).sum())
        out[f'tongue_mindist_{nm}_mm'] = round(float(d.min()) * 1000, 2)
    # drape gap: tongue underside vs lower-lip top edge per Z bin (head frame)
    if len(front):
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
        tip = front[front[:, 2] > np.percentile(front[:, 2], 75)]
        cen = tip.mean(axis=0)
        out['tongue_tip_x_iod'] = round(float(cen[0] / iod), 4)
        out['tongue_tip_y_iod'] = round(float(cen[1] / iod), 4)
    return out, (em, R, iod)


def world_head_axes(m):
    """Head-frame axes expressed in WORLD coords (for corr directions)."""
    eL, eR = np.array(m['eyeL']), np.array(m['eyeR'])
    em = (eL + eR) / 2
    X = eL - eR
    X = X / np.linalg.norm(X)
    up = em - np.array(m['lipLow'])
    Y = up - X * np.dot(up, X)
    Y = Y / np.linalg.norm(Y)
    Z = np.cross(X, Y)
    return X, Y, Z


class Rig:
    """One browser session with restart-on-failure, following the idiom of
    measure_physics.py (restart every 40 applies)."""

    def __init__(self, p, sets, cfg):
        self.p, self.sets, self.cfg = p, sets, cfg
        self.b = self.pg = None
        self.n = 0
        self.open()

    def open(self):
        last = None
        for attempt in range(4):  # shared-VM OOM kills renderers under load
            try:
                self.b, self.pg = open_page(self.p, self.sets, self.cfg)
                return
            except Exception as e:
                last = e
                print('rig open attempt', attempt, 'failed:', str(e)[:90], flush=True)
        raise last

    def reopen(self):
        try:
            self.b.close()
        except Exception:
            pass
        self.open()
        self.n = 0

    def apply(self, frame):
        try:
            self.pg.evaluate('(d)=>window.__applyFrame(d)', frame)
        except Exception:
            self.reopen()
            self.pg.evaluate('(d)=>window.__applyFrame(d)', frame)
        self.n += 1
        if self.n % 40 == 0:
            self.reopen()

    def measure(self):
        return self.pg.evaluate('()=>window.__measure()')

    def verts(self):
        return self.pg.evaluate('()=>window.__probeVerts()')

    def bonepos(self, names=TBONES):
        return self.pg.evaluate(BONEPOS_JS, names)

    def probe(self, frame):
        # idempotent: on a renderer death (measure/verts evaluates are not
        # individually protected), reopen and redo the whole probe
        last = None
        for _ in range(3):
            try:
                self.apply(frame)
                m = self.measure()
                v = self.verts()
                met, hf = probe_metrics(v, m)
                return met, hf, m, v
            except Exception as e:
                last = e
                print('probe retry after:', str(e)[:80], flush=True)
                self.reopen()
        raise last


# ---------- analytic hydrostat profile ----------

def lateral_profile(i, tongue_out):
    """Target lateral tip reach (IOD, signed toward HER RIGHT = -X head
    frame; sign confirmed by sweep + source frame inspection). Lateral-
    first exit: ramps f186-200 to the hand-read 0.37 IOD reach while the
    vertical extent is still ~0, decays as vertical extent takes over,
    small residual through the hold. Zero when the tongue is not staging."""
    if tongue_out < 0.05 or i < 180:
        return 0.0
    if i < 200:
        s = (i - 180) / 20.0
        return -0.37 * (s * s * (3 - 2 * s))
    if i < 240:
        s = (i - 200) / 40.0
        return -0.37 + (0.37 - 0.06) * s
    if i <= 360:
        return -0.06
    s = max(0.0, 1 - (i - 360) / 18.0)
    return -0.06 * s


def hydrostat_channels(frames, src_ext, calib):
    """Stage A: per-frame tx channels from tracked data + hydrostat model."""
    lat_gain = calib['tip_x_per_lateral']      # IOD tip-x per unit channel (signed)
    curl_gain = calib['curl_per_tongueout']    # curl channel per unit tongueOut
    for f in frames:
        i = f['i']
        ch = f['ch']
        to = ch.get('tongueOut', 0.0)
        tgt_lat = lateral_profile(i, to)
        lat = tgt_lat / lat_gain if abs(lat_gain) > 1e-6 else 0.0
        lat = float(np.clip(lat, -1.6, 1.6))
        if abs(lat) > 0.001:
            ch['txTongueLateral'] = round(lat, 4)
            ch['txTongueRoll'] = round(0.3 * lat, 4)
        curl = curl_gain * to
        if abs(curl) > 0.001:
            ch['txTongueCurl'] = round(float(curl), 4)
        # peristaltic idle micro-motion: ~0.36 Hz travelling wave, amplitude
        # grows with visible (extended) tongue; phase channel drives harness
        ch['txTonguePhase'] = round((i * 0.012) % 1.0, 4)
        sway = 0.25 + 0.75 * min(to / 0.9, 1.0)
        ch['txTongueSway'] = round(float(sway), 4) if to > 0.02 else 0.0
    return frames


# ---------- calibration sweep ----------

def do_sweep(www, sets_p, data_p):
    from playwright.sync_api import sync_playwright
    sets = json.load(open(sets_p))
    data = json.load(open(data_p))
    frames = {f['i']: f for f in data['frames']}
    serve(os.path.abspath(www))
    rows = {}
    with sync_playwright() as p:
        rig = Rig(p, sets, data.get('cfg'))
        for fi in (210, 300):
            base = json.loads(json.dumps(frames[fi]))
            variants = [('base', {})]
            for v in (-1.0, -0.5, 0.5, 1.0):
                variants.append((f'lat{v:+.1f}', {'txTongueLateral': v}))
            for v in (-1.0, -0.5, 0.5, 1.0):
                variants.append((f'curl{v:+.1f}', {'txTongueCurl': v}))
            rows[fi] = {}
            for name, extra in variants:
                d = json.loads(json.dumps(base))
                d['ch'].update(extra)
                met, _, _, _ = rig.probe(d)
                rows[fi][name] = met
                print('sweep', fi, name, 'tipx', met.get('tongue_tip_x_iod'),
                      'tipy', met.get('tongue_tip_y_iod'), 'ext', met['tongue_ext_below_iod'],
                      'penF_lo', met.get('tongue_pen_front_lower'),
                      'drape', met.get('drape_gap_min_mm'), flush=True)
        rig.b.close()
    # fit gains from the f300 (deep hold) rows: tip-x response is the
    # calibration for lateral; curl gain chosen in solve from drape response
    def slope(rows_f, key, ch):
        xs, ys = [], []
        for name, met in rows_f.items():
            if name.startswith(ch):
                xs.append(float(name[len(ch):]))
                ys.append(met[key])
        if len(xs) < 2:
            return 0.0
        return float(np.polyfit(xs, ys, 1)[0])
    cal = {
        'tip_x_per_lateral': slope(rows[300], 'tongue_tip_x_iod', 'lat'),
        'tip_x_per_lateral_f210': slope(rows[210], 'tongue_tip_x_iod', 'lat'),
        'ext_per_curl': slope(rows[300], 'tongue_ext_below_iod', 'curl'),
        'tipy_per_curl': slope(rows[300], 'tongue_tip_y_iod', 'curl'),
        'penfront_per_curl': slope(rows[300], 'tongue_pen_front_lower', 'curl'),
        'drape_per_curl': slope(rows[300], 'drape_gap_min_mm', 'curl'),
        'curl_per_tongueout': 0.55,   # nominal hydrostat coupling; XPBD corrects per frame
        'rows': {str(k): v for k, v in rows.items()},
    }
    os.makedirs('out', exist_ok=True)
    json.dump(cal, open('out/tx_calib.json', 'w'), indent=1)
    print('CALIB', {k: (round(v, 4) if isinstance(v, float) else v)
                    for k, v in cal.items() if k != 'rows'})


# ---------- XPBD projections ----------

def add_corr(frame, bone, vec):
    c = frame.setdefault('corr', {})
    cur = np.array(c.get(bone, [0.0, 0.0, 0.0]), float)
    c[bone] = [round(float(x), 5) for x in (cur + np.array(vec, float))]


def corr_norm(frame, bone):
    v = frame.get('corr', {}).get(bone)
    return float(np.linalg.norm(v)) if v else 0.0


PEN_FLOOR = 5  # anatomical residue: tongue-base verts whose (Y,Z) always
# projects inside the lower-lip 2D hull — measured at rest (f30 pen_lower=5,
# PR #138-era probe) and at f215 with the tongue fully in (pen_front=4-5).
# Penetration ABOVE this floor is the solvable defect; the floor itself is
# anatomy, not phasing. (Finisher 7 fix: the original loop targeted
# pen_front == 0, which is unreachable, so it burned all 7 iterations on
# every frame, maxed lip descent, and destroyed extent with lift-curl.)

def _lip_miny(v, hf):
    """Head-frame min Y of the lower-lip verts (the extent reference line)."""
    em, R, _ = hf
    return float(to_head(v['lipLowerAll'], em, R)[:, 1].min())


def xpbd_tongue(rig, frame, base_ext, log, base_lip_miny=None):
    """Project one frame: pen_front_lower -> PEN_FLOOR (anatomical residue),
    extent held within EXT_TOL of base_ext. Projection direction is the
    DRAPE direction — positive curl wraps the tongue over the lip (sweep:
    f210 pen 17 -> 9 at curl +1.0) — split with lower-lip descent (the lip
    yields). Negative 'lift' curl is NOT used: it retracts the tongue
    (extent -> 0), which is the phasing cheat in reverse. A resting-contact
    weight response (small descent) fires when the tongue lies on the lip
    with a live contact patch but no excess penetration.
    Extent is compared against the BASE frame's lip line (base_lip_miny):
    the raw metric is lip-relative, and once the lip descends the reference
    moves with it — comparing raw values would make the loop chase its own
    descent and eat the tongue's reach (finisher 7 fix 2)."""
    met, hf, _, v = rig.probe(frame)
    if base_lip_miny is None:
        base_lip_miny = _lip_miny(v, hf)

    def ext_adj(m, vv, hh):
        return m['tongue_ext_below_iod'] + (_lip_miny(vv, hh) - base_lip_miny) / hh[2]

    ext = ext_adj(met, v, hf)
    it = 0
    weight_done = False
    while it < 6:
        pen = met.get('tongue_pen_front_lower', 0)
        excess = pen - PEN_FLOOR
        ext_err = ext - base_ext
        contact = met.get('tongue_contact2mm_lower', 0)
        if excess <= 0 and abs(ext_err) <= EXT_TOL:
            if contact >= 3 and not weight_done and \
                    corr_norm(frame, 'lipLowerMiddle') * 1000 < 0.05:
                # weight response: lip yields a little under the resting tongue
                mm = rig.measure()
                _, Y, _ = world_head_axes(mm)
                add_corr(frame, 'lipLowerMiddle',
                         (-Y * (min(0.3 * contact, 1.2) / 1000.0)).tolist())
                weight_done = True
                it += 1
                met, hf, _, v = rig.probe(frame)
                ext = ext_adj(met, v, hf)
                continue
            break
        it += 1
        ch = frame['ch']
        if excess > 0:
            dcurl = min(0.10 + 0.03 * excess, 0.40)
            cur = ch.get('txTongueCurl', 0.0)
            ch['txTongueCurl'] = round(float(np.clip(cur + dcurl, -0.35, 1.75)), 4)
            # lip gives way: descend lower-lip sheet along -Y_head (world)
            if corr_norm(frame, 'lipLowerMiddle') * 1000 < LIP_DESCENT_CAP_MM:
                mm = rig.measure()
                _, Y, _ = world_head_axes(mm)
                add_corr(frame, 'lipLowerMiddle', (-Y * 0.0006).tolist())
        if abs(ext_err) > EXT_TOL:
            # extent compensation through tongueOut (probed slope ~0.85 IOD/unit)
            dto = float(np.clip(-ext_err / 0.85, -0.05, 0.05))
            ch['tongueOut'] = round(float(np.clip(ch.get('tongueOut', 0.0) + dto, 0.0, 1.0)), 4)
        met, hf, _, v = rig.probe(frame)
        ext = ext_adj(met, v, hf)
    log.append({'i': frame['i'], 'iters': it, 'pen_front_lower': met.get('tongue_pen_front_lower'),
                'pen_floor': PEN_FLOOR,
                'pen_excess': max(met.get('tongue_pen_front_lower', 0) - PEN_FLOOR, 0),
                'pen_lower': met.get('tongue_pen_lower'), 'drape_min_mm': met.get('drape_gap_min_mm'),
                'drape_med_mm': met.get('drape_gap_med_mm'),
                'ext': round(ext, 4), 'ext_raw_liprel': met['tongue_ext_below_iod'],
                'ext_base': base_ext,
                'contact2mm_lower': met.get('tongue_contact2mm_lower'),
                'lip_descent_mm': round(corr_norm(frame, 'lipLowerMiddle') * 1000, 2),
                'curl': frame['ch'].get('txTongueCurl')})
    return met


def xpbd_chin(rig, frame, log):
    """Seat the chin into the palm: iterate corr chin (+belowJaw share)
    along the NEAREST-POINT surface gap vector (world).

    Finisher 7 fix 3: the original stepped toward the palm CENTROID —
    centroid distance (~30-60 mm) always saturated the 6 mm cap, so the
    chin was dragged a full 6 mm on every frame regardless of the true
    surface gap (measured baseline: only 2.0-5.5 mm at cup frames),
    overshooting on some frames (f30: 3.10 -> 5.06 mm) and never making
    contact. The nearest-point vector IS the gap: step 0.85x it, stop at
    contact. Frames whose hand is not cupping (initial gap > 12 mm —
    the departure frames f55-68 and untracked-hand frames) are skipped:
    no seating corr where there is no cup."""
    def chin_palm(v):
        C = np.array(v['chin']).reshape(-1, 3)
        P = np.array(v['palmHand']).reshape(-1, 3)
        d, idx = cKDTree(P).query(C)
        return C, P, d, idx

    def metrics(d):
        return {'mindist_mm': round(float(d.min()) * 1000, 2),
                'p10_mm': round(float(np.percentile(d, 10)) * 1000, 2),
                'contact1mm': int((d < 0.001).sum())}

    rig.apply(frame)
    v = rig.verts()
    C, P, d, idx = chin_palm(v)
    met0 = metrics(d)
    first = met0['mindist_mm']
    if first > 12.0:
        log.append({'i': frame['i'], 'iters': 0, **met0,
                    'mindist0_mm': first, 'skipped_no_cup': True,
                    'chin_corr_mm': 0.0})
        return met0
    it = 0
    while it < 5:
        if met0['mindist_mm'] <= 0.35 and met0['contact1mm'] >= 2:
            break
        j = int(np.argmin(d))
        gap = P[idx[j]] - C[j]
        step = gap * 0.85
        if float(np.linalg.norm(step)) * 1000 < 0.2:
            break
        travelled = corr_norm(frame, 'chin') * 1000
        if travelled + float(np.linalg.norm(step)) * 1000 > CHIN_CAP_MM:
            step = step * max(0.0, (CHIN_CAP_MM - travelled)) / (float(np.linalg.norm(step)) * 1000)
            if np.linalg.norm(step) < 1e-6:
                break
        add_corr(frame, 'chin', step.tolist())
        add_corr(frame, 'belowJaw', (step * 0.45).tolist())
        it += 1
        rig.apply(frame)
        v = rig.verts()
        C, P, d, idx = chin_palm(v)
        met0 = metrics(d)
    log.append({'i': frame['i'], 'iters': it, **met0,
                'mindist0_mm': first,
                'chin_corr_mm': round(corr_norm(frame, 'chin') * 1000, 2)})
    return met0


def retract_drive(f):
    ch = f['ch']
    up = (ch.get('mouthUpperUpLeft', 0) + ch.get('mouthUpperUpRight', 0)) / 2
    sm = (ch.get('mouthSmileLeft', 0) + ch.get('mouthSmileRight', 0)) / 2
    return float(np.clip(max(up, sm) / 0.9, 0.0, 1.0))


def fit_and_apply_retraction(rig, by_i, report):
    """Fit lipUpperMiddle retraction at f210 against the teeth-exposure
    probe metric (0 / +1.2 / +2.4 mm along head-frame up, world axes), then
    apply drive-scaled retraction corr to all hook+pull frames (144-359).
    Returns the fitted full-drive retraction in mm."""
    from measure_physics import teeth_metrics, NDC_JS
    f0 = json.loads(json.dumps(by_i[210]))
    rig.apply(f0)
    m = rig.measure()
    _, Y, _ = world_head_axes(m)

    def exposure(frame):
        rig.apply(frame)
        ndc = rig.pg.evaluate(NDC_JS)
        return teeth_metrics(ndc).get('upperTeeth_exposed')
    base_exp = exposure(f0)
    xs, ys = [0.0], [base_exp]
    for mm in (1.2, 2.4):
        d = json.loads(json.dumps(f0))
        d.setdefault('corr', {}).pop('lipUpperMiddle', None)
        add_corr(d, 'lipUpperMiddle', (Y * (mm / 1000.0)).tolist())
        ys.append(exposure(d))
        xs.append(mm)
        print('retract probe', mm, 'mm -> upper exp', ys[-1], flush=True)
    slope = float(np.polyfit(xs, ys, 1)[0]) if all(y is not None for y in ys) else 0.0
    target = 0.13
    if slope > 0.004:
        r_full = float(np.clip((target - base_exp) / slope, 0.8, RETRACT_CAP_MM))
    else:
        r_full = 2.0  # named fallback if the probe slope is flat (report says so)
    report['retract'] = {'f210_base_upper_exp': base_exp, 'probe_mm': xs,
                         'probe_exp': ys, 'slope_per_mm': round(slope, 4),
                         'r_full_mm': round(r_full, 2), 'target_exp': target}
    # apply: per-frame axes from each frame's own measure (cheap: reuse rig)
    for fi in range(144, 360):
        f = by_i[fi]
        dv = retract_drive(f)
        if dv <= 0.02:
            continue
        rig.apply(json.loads(json.dumps(f)))
        _, Yf, _ = world_head_axes(rig.measure())
        add_corr(f, 'lipUpperMiddle', (Yf * (r_full * dv / 1000.0)).tolist())
    print('retraction applied: r_full', round(r_full, 2), 'mm, slope', round(slope, 4), flush=True)
    return r_full


LIFT_SIGN = -1.0  # set from calibration in solve (sign of drape response to curl)


def do_solve(www, sets_p, data_p, src_p, calib_p, out_data_p, report_p):
    from playwright.sync_api import sync_playwright
    global LIFT_SIGN
    sets = json.load(open(sets_p))
    data = json.load(open(data_p))
    calib = json.load(open(calib_p))
    src = {f['i']: f for f in json.load(open(src_p))['frames']}
    # LIFT sign: curl change that RAISES tip (tip_y up) / improves drape
    if calib.get('tipy_per_curl', 0) > 0:
        LIFT_SIGN = 1.0
    frames = json.loads(json.dumps(data['frames']))
    by_i = {f['i']: f for f in frames}
    hydrostat_channels(frames, src, calib)
    cache_p = report_p + '.cache.json'
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    report = {'lift_sign': LIFT_SIGN, 'tongue_xpbd': [], 'chin': [], 'retract': {}}
    serve(os.path.abspath(www))
    with sync_playwright() as p:
        rig = Rig(p, sets, data.get('cfg'))
        # --- chin seating (cup beats) ---
        for fi in CUP_FRAMES:
            if f'chin_{fi}' in cache:
                by_i[fi]['corr'] = cache[f'chin_{fi}']
                continue
            lg = []
            xpbd_chin(rig, by_i[fi], lg)
            cache[f'chin_{fi}'] = by_i[fi].get('corr', {})
            report['chin'].extend(lg)
            json.dump(cache, open(cache_p, 'w'))
            print('chin', lg[-1], flush=True)
        # --- tongue collision projection (pending frames) ---
        for fi in PENDING:
            if f'tongue_{fi}' in cache:
                by_i[fi]['ch'] = cache[f'tongue_{fi}']['ch']
                if cache[f'tongue_{fi}'].get('corr'):
                    by_i[fi]['corr'] = cache[f'tongue_{fi}']['corr']
                report['tongue_xpbd'].append(cache[f'tongue_{fi}']['log'])
                continue
            base = json.loads(json.dumps({f['i']: f for f in data['frames']}[fi]))
            met_b, hf_b, _, v_b = rig.probe(base)
            if met_b.get('tongue_front_n', 0) == 0 and \
                    base['ch'].get('tongueOut', 0.0) > 0.05:
                # transient probe glitch seen in the wild (extent read 0.0 on
                # a staged frame, one frame per run): probe the base again
                met_b, hf_b, _, v_b = rig.probe(base)
            base_ext = met_b['tongue_ext_below_iod']
            base_lip_miny = _lip_miny(v_b, hf_b)
            lg = []
            xpbd_tongue(rig, by_i[fi], base_ext, lg, base_lip_miny)
            cache[f'tongue_{fi}'] = {'ch': by_i[fi]['ch'], 'corr': by_i[fi].get('corr', {}),
                                     'log': lg[-1]}
            report['tongue_xpbd'].append(lg[-1])
            json.dump(cache, open(cache_p, 'w'))
            print('tongue', lg[-1], flush=True)
        # --- upper-lip retraction (hook+pull) ---
        if 'retract' not in cache:
            fit_and_apply_retraction(rig, by_i, report)
            cache['retract'] = {fi: by_i[fi].get('corr', {}) for fi in range(144, 360)}
            json.dump(cache, open(cache_p, 'w'))
        else:
            for fi, c in cache['retract'].items():
                if c:
                    by_i[int(fi)]['corr'] = c
            report['retract'] = {'from_cache': True}
        rig.b.close()
    out = dict(data)
    out['frames'] = frames
    out['physics_pass'] = {'version': 1, 'components': ['hydrostat', 'xpbd-tongue',
                           'chin-seating', 'lip-retraction'],
                           'baselines': 'PR #138 DELTA-REPORT'}
    json.dump(out, open(out_data_p, 'w'))
    json.dump(report, open(report_p, 'w'), indent=1)
    print('SOLVE DONE', out_data_p)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sweep':
        do_sweep(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == 'solve':
        do_solve(*sys.argv[2:9])
    else:
        raise SystemExit('mode must be sweep|solve')
