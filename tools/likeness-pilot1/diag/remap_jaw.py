"""Jaw re-map (diagnostic 1) — corrected version.

Measured facts shaping the scope (inspect_chin.py, silhouette_plot.png):
- The template head has NO chin below the mouth: extraction cut at the
  head-bone height leaves a flat ragged cut edge at z~1.606, only ~5.7 px
  below the lower lip; the photo's lower-lip->chin is 24.8 px. So there is
  no chin-bottom silhouette to map to — the bottom silhouette IS the cut
  edge. This re-map can only order the chin landmarks correctly ALONG that
  cut edge; it cannot conjure a chin.
- The forehead arc (10, 338, 297, 332, 284, plus 251/54/103/67/109 on the
  upper sides) is NOT silhouette: those points sit on the interior forehead
  (current pixel_dist 0.9-3.8 px, already good). Unchanged.
- The cheek arc (389, 356, 454, 323, 93, 234, 127, 162, 21) is already
  mapped within 0.2-3.9 px — and the outer contour there is the EAR (tips
  at x=82/397, py 240-300), not the cheek, so mapping cheek landmarks to
  the outer contour would put them on ear verts. Unchanged.
- The genuinely broken part is the chin / lower-jaw arc: MediaPipe on the
  template render hallucinates the chin landmarks 21-47 px below the cut
  edge (where a real chin would be), so nearest-vertex assignment scatters
  them across cut-edge verts (136 and 150 even share vertex 2331).

Scope: the 17 landmarks whose render position is at/below py 345 (below
the ears), in canonical right-to-left order through the chin:
  361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
  172, 58, 132.
Method: jaw chain = the outer-contour run with py >= 340 containing the
bottom-most point, ordered right -> left through the bottom (the cut
edge). Anchor the two curves at the chin bottom (landmark 152 <-> chain
bottom-most point) and assign each landmark the chain vertex at the same
SIGNED arc-length distance from the anchor as the landmark sits from 152
along the identity lower arc (Pa_px). No stretching to fill the chain:
landmarks past a chain end are clamped to it and flagged.
"""
import json, numpy as np, os
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
DIAG = os.path.join(BASE, "diag")
b = np.load(f"{BASE}/basis/basis.npz")
V = b["mean"].astype(float).reshape(-1, 3)
lmap_orig = json.load(open(os.path.join(DIAG, "landmark_map_orig.json")))
lmap = lmap_orig["map"]
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
Vpx = np.stack([(V[:, 0]-cx)/ortho*Wd + Wd/2, Hd/2-(V[:, 2]-cz)/ortho*Hd], axis=1)
c = np.load(os.path.join(DIAG, "silhouette_contour.npz"))
cnt = c["cnt_px"]; near = c["nearest_vert"]
render_lm = np.load(os.path.join(DIAG, "render_lm_px.npy"))

def load_lm(p):
    d = json.load(open(p)); lm = d.get("landmarks", d)
    if isinstance(lm, list) and lm and isinstance(lm[0], dict):
        lm = [[e["x"], e["y"], e["z"]] for e in lm]
    return np.array(lm, float)
P = load_lm(f"{BASE}/landmarks/identity_landmarks.json")
vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
T = V[vidx]
Tpx = (T[:, 0]-cx)/ortho*Wd + Wd/2; Tpy = Hd/2-(T[:, 2]-cz)/ortho*Hd
def umeyama_2d(src, dst):
    mu_s, mu_d = src.mean(0), dst.mean(0)
    X, Y = src-mu_s, dst-mu_d
    cov = X.T@Y/len(src); U, S, Vt = np.linalg.svd(cov)
    D = np.diag([1, np.linalg.det(Vt.T@U.T)]); R = Vt.T@D@U.T
    s = len(src)*(S*np.diag(D)).sum()/(X**2).sum()
    return s, R, mu_d-s*R@mu_s
T2 = np.stack([Tpx/Wd, Tpy/Hd], axis=1)
s, R, t = umeyama_2d(P[:, :2], T2)
Pa = (s*(P[:, :2]@R.T))+t
Pa_px = np.stack([Pa[:, 0]*Wd, Pa[:, 1]*Hd], axis=1)

# --- the 17 chin / lower-jaw landmarks, canonical right -> left ---
REM = [361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
       172, 58, 132]
assert REM[8] == 152  # chin bottom is the anchor (index 8)
print("remap scope: %d landmarks, render py %.1f..%.1f" % (
    len(REM), render_lm[REM, 1].min(), render_lm[REM, 1].max()))

# --- jaw chain: contour run with py >= 340 containing the bottom point ---
N = len(cnt)
ibot = int(np.argmax(cnt[:, 1]))
# walk both directions from ibot while py >= 340
def walk(start, step):
    out = [start]
    i = start
    while True:
        j = (i+step) % N
        if cnt[j, 1] < 340 or j == start:
            break
        out.append(j)
        i = j
    return out
down_left = walk(ibot, +1)   # one direction along the loop
down_right = walk(ibot, -1)  # the other direction
print("bottom pt %s ; walk +1: %d pts to %s ; walk -1: %d pts to %s" % (
    np.round(cnt[ibot], 1), len(down_left), np.round(cnt[down_left[-1]], 1),
    len(down_right), np.round(cnt[down_right[-1]], 1)))
# chain ordered right -> left through the bottom: reverse one walk so the
# right side comes first. Which walk is the right side? Its far end has
# larger x.
if cnt[down_right[-1], 0] > cnt[down_left[-1], 0]:
    right_walk, left_walk = down_right, down_left
else:
    right_walk, left_walk = down_left, down_right
chain_idx = list(reversed(right_walk)) + [ibot] + list(reversed(left_walk))
# NOTE: right_walk goes ibot -> right end; reversed = right end -> ibot.
# left_walk goes ibot -> left end; reversed would be left end -> ibot, so
# use it forward instead: chain = right_end..ibot..left_end
chain_idx = list(reversed(right_walk)) + left_walk[1:]
chain = cnt[chain_idx]
chain_vert = near[chain_idx]
# dedupe consecutive duplicate vertices
ded = [0]
for k in range(1, len(chain)):
    if chain_vert[k] != chain_vert[ded[-1]]:
        ded.append(k)
chain, chain_vert = chain[ded], chain_vert[ded]
print("chain: %d pts, %d unique verts, x %.1f..%.1f y %.1f..%.1f" % (
    len(chain), len(set(chain_vert.tolist())),
    chain[:, 0].min(), chain[:, 0].max(), chain[:, 1].min(), chain[:, 1].max()))
print("chain ends: right %s  left %s  bottom %s" % (
    np.round(chain[0], 1), np.round(chain[-1], 1),
    np.round(chain[np.argmax(chain[:, 1])], 1)))
seg = np.linalg.norm(np.diff(chain, axis=0), axis=1)
cum = np.concatenate([[0], np.cumsum(seg)])
print("chain arc total: %.1f px" % cum[-1])
# --- two-sided fractions, chin anchored at the midline ---
# The photo's jaw arc is strongly ASYMMETRIC (right side 202.8 px from
# the chin, left side 147.0 px — the head is slightly yawed in the photos,
# chin shifted ~31 px left of the cheek midpoint). A single whole-arc
# fraction would drag the chin vertex off the midline (fraction 0.58 ->
# x~209). Anatomy says 152 IS the midline chin point, so: split both
# curves at the chin, anchor 152 to the chain point nearest the midline
# (x~240, y>=420), and assign each SIDE by fraction along its own sub-arc.
# The yaw asymmetry then stays in the FIT ERROR where it belongs, instead
# of being baked into the map.
mid_px = (0.0-cx)/ortho*Wd + Wd/2
cand = np.where(chain[:, 1] >= 420)[0]
i_mid = int(cand[np.argmin(np.abs(chain[cand, 0]-mid_px))])
print("midline anchor: chain pt %s (midline px %.1f)" % (np.round(chain[i_mid], 1), mid_px))
# trim chain ends to the template's own end landmarks (361 / 132)
tp361 = np.array([Tpx[361], Tpy[361]])
tp132 = np.array([Tpx[132], Tpy[132]])
i_start = int(np.argmin(np.linalg.norm(chain-tp361, axis=1)))
i_end = int(np.argmin(np.linalg.norm(chain-tp132, axis=1)))
print("chain trim: start -> %s ; end -> %s" % (np.round(chain[i_start], 1), np.round(chain[i_end], 1)))
# identity sub-arc fractions (Pa_px), split at 152 (index 8 in REM)
pts_id = Pa_px[REM]
seg_id = np.linalg.norm(np.diff(pts_id, axis=0), axis=1)
cum_id = np.concatenate([[0], np.cumsum(seg_id)])
frac_right = (cum_id[:9]-cum_id[0])/(cum_id[8]-cum_id[0])   # 361..152
frac_left = (cum_id[8:]-cum_id[8])/(cum_id[-1]-cum_id[8])   # 152..132
print("identity right sub-arc %.1f px, left sub-arc %.1f px" % (
    cum_id[8]-cum_id[0], cum_id[-1]-cum_id[8]))
# chain sub-arcs
cum_r = cum[i_start:i_mid+1] - cum[i_start]      # start..mid
cum_l = cum[i_mid:i_end+1] - cum[i_mid]          # mid..end
print("chain right sub-arc %.1f px, left sub-arc %.1f px" % (cum_r[-1], cum_l[-1]))
# unified lookup: for each landmark, (sub-chain cum array, offset, fraction)
frac_id = np.concatenate([frac_right, frac_left[1:]])
sub = ([(cum_r, i_start)]*9) + ([(cum_l, i_mid)]*8)
print("identity chin fraction of whole arc: %.3f (NOT used — sides split at chin)" % (cum_id[8]/cum_id[-1]))

# --- assign by fraction within each side ---
new_map = {}
changes = []
used = -1
clamped = []
for k, lm_i in enumerate(REM):
    subcum, off = sub[k]
    target = frac_id[k]*subcum[-1]
    j = int(np.searchsorted(subcum, target))
    j = min(max(j, 0), len(subcum)-1)
    # nearest of the bracketing chain points
    if 0 < j < len(subcum) and abs(subcum[j-1]-target) < abs(subcum[j]-target):
        j -= 1
    j = off + j  # index into the full chain
    if j <= used:
        j = used+1
    if j >= len(chain):
        j = len(chain)-1
        clamped.append(lm_i)
    used = j
    v_new = int(chain_vert[j])
    v_old = int(lmap[str(lm_i)]["vertex"])
    pd_old = float(lmap[str(lm_i)]["pixel_dist"])
    pd_new = float(np.linalg.norm(render_lm[lm_i]-Vpx[v_new]))
    new_map[lm_i] = (v_new, pd_new)
    changes.append({"landmark": lm_i, "old_vertex": v_old, "new_vertex": v_new,
                    "pixel_dist_old": pd_old, "pixel_dist_new": round(pd_new, 2),
                    "arc_fraction_identity": round(float(frac_id[k]), 4),
                    "chain_xy": [round(float(chain[j][0]), 1), round(float(chain[j][1]), 1)],
                    "clamped_to_chain_end": lm_i in clamped})
    print(f"  lm {lm_i:3d}: vert {v_old:5d} -> {v_new:5d}  pxdist {pd_old:6.2f} -> {pd_new:6.2f}  "
          f"frac {frac_id[k]:.3f} {'CLAMPED' if lm_i in clamped else ''}")
n_changed = sum(1 for ch in changes if ch["old_vertex"] != ch["new_vertex"])
pd_new_all = np.array([ch["pixel_dist_new"] for ch in changes])
pd_old_all = np.array([ch["pixel_dist_old"] for ch in changes])
print("changed: %d / 17 ; clamped: %s" % (n_changed, clamped))
print("remapped pixel_dist: old median %.2f p90 %.2f max %.2f | new median %.2f p90 %.2f max %.2f" % (
    np.median(pd_old_all), np.percentile(pd_old_all, 90), pd_old_all.max(),
    np.median(pd_new_all), np.percentile(pd_new_all, 90), pd_new_all.max()))
# whole-map pixel_dist after the change
all_pd = np.array([lmap[str(i)]["pixel_dist"] for i in range(468)], dtype=float)
for ch in changes:
    all_pd[ch["landmark"]] = ch["pixel_dist_new"]
print("whole map pixel_dist after remap: median %.2f p90 %.2f max %.2f ; n>20px: %d (was %d)" % (
    np.median(all_pd), np.percentile(all_pd, 90), all_pd.max(),
    int((all_pd > 20).sum()), int((np.array([lmap[str(i)]['pixel_dist'] for i in range(468)]) > 20).sum())))

# --- write the new map ---
new_lmap = json.loads(json.dumps(lmap_orig))
for lm_i, (v_new, pd_new) in new_map.items():
    e = new_lmap["map"][str(lm_i)]
    e["vertex"] = v_new
    e["pixel_dist"] = round(pd_new, 2)
    e["weight"] = 1.0 if pd_new <= 3.0 else (0.5 if pd_new <= 8.0 else 0.25)
new_lmap["source_render"] = "template_front.png + silhouette re-map (diag/remap_jaw.py)"
new_lmap["remap_note"] = ("Chin/lower-jaw arc (17 landmarks, 361..132 through chin 152) "
    "re-mapped to true outer-silhouette (cut-edge) vertices by arc-length "
    "FRACTION along the jaw curve (chain trimmed to the template's own 361/132 "
    "positions). Forehead arc and cheek arc unchanged: forehead is interior "
    "(no silhouette there), cheek arc already maps within 0.2-3.9 px and the "
    "outer contour at cheek height is the EAR, not the cheek. Template has no "
    "chin below the mouth (cut edge z~1.606); chin landmarks map to cut-edge "
    "vertices, so pixel_dist stays large — MediaPipe on the render hallucinates "
    "the chin ~45 px below the cut edge.")
with open(os.path.join(DIAG, "landmark_map_remapped.json"), "w") as f:
    json.dump(new_lmap, f, indent=1)
with open(os.path.join(BASE, "basis/landmark_map.json"), "w") as f:
    json.dump(new_lmap, f, indent=1)
report = {"method": "silhouette arc-length FRACTION re-map (see remap_jaw.py header)",
          "remapped_landmarks": REM,
          "unchanged_reason": {"forehead_arc": "interior forehead, no silhouette; current pixel_dist 0.9-3.8px",
                               "cheek_arc": "already 0.2-3.9px; outer contour at cheek height is the EAR"},
          "chain_points": int(i_end-i_start+1),
          "chain_arc_px": round(float(cum[i_end]-cum[i_start]), 1),
          "chain_trimmed_to_template_endpoints": {"start_landmark": 361, "end_landmark": 132},
          "midline_anchor": [round(float(chain[i_mid][0]), 1), round(float(chain[i_mid][1]), 1)],
          "identity_arc_px": round(float(cum_id[-1]), 1),
          "identity_right_subarc_px": round(float(cum_id[8]-cum_id[0]), 1),
          "identity_left_subarc_px": round(float(cum_id[-1]-cum_id[8]), 1),
          "changed": n_changed, "clamped": clamped,
          "pixel_dist_remapped": {"old": {"median": round(float(np.median(pd_old_all)), 2),
             "p90": round(float(np.percentile(pd_old_all, 90)), 2), "max": round(float(pd_old_all.max()), 2)},
             "new": {"median": round(float(np.median(pd_new_all)), 2),
             "p90": round(float(np.percentile(pd_new_all, 90)), 2), "max": round(float(pd_new_all.max()), 2)}},
          "changes": changes}
with open(os.path.join(DIAG, "jaw_remap_report.json"), "w") as f:
    json.dump(report, f, indent=1)
print("WROTE diag/landmark_map_remapped.json + installed as basis/landmark_map.json + diag/jaw_remap_report.json")
