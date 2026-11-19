// Directional clearance floor IN THE HEAD FRAME, from the BodySDF (the
// collision truth). For each (h, az) cell: step r along the frame-horizontal
// direction from the frame axis; floor = exit radius of the FIRST inside
// segment (the axis-connected body: head/neck/torso). Stray far blobs (the
// body GLB's own bundled hair, arms) are NOT chased — hair near the axis is
// the floor's job; dynamic contact is the solver's. Zero cells (ray never
// inside) are filled from nearest filled neighbours (az first, then h).
// Output: work/floor-table.json {hs desc, azs, R} for assemble_final2.py.
import { readFileSync, writeFileSync } from 'node:fs';
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');
const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));
const F = JSON.parse(readFileSync('/home/hatch/workspace/_afro-refit-20261110/work/head-frame.json', 'utf8'));
const H = F.head, SD = F.side, UP = F.up, FW = F.fwd;
const pt = (h, azDeg, r) => {
  const th = azDeg * Math.PI / 180, s = Math.sin(th), c = Math.cos(th);
  const dx = SD[0] * s + FW[0] * c, dy = SD[1] * s + FW[1] * c, dz = SD[2] * s + FW[2] * c;
  return [H[0] + UP[0] * h + dx * r, H[1] + UP[1] * h + dy * r, H[2] + UP[2] * h + dz * r];
};
const hs = []; for (let h = 0.165; h >= -0.305; h -= 0.005) hs.push(+h.toFixed(3));
const azs = []; for (let a = 0; a < 360; a += 5) azs.push(a);
const R = [];
for (const h of hs) {
  const row = [];
  for (const az of azs) {
    let floor = 0, inSeg = false;
    for (let r = 0.002; r <= 0.40; r += 0.002) {
      const p = pt(h, az, r);
      const inside = sdf.sample(p[0], p[1], p[2]) < 0;
      if (inside) inSeg = true;
      if (inSeg && !inside) { floor = r; break; }
    }
    row.push(+floor.toFixed(4));
  }
  R.push(row);
}
// fill zeros: nearest filled along az (wrap), then along h
for (let i = 0; i < hs.length; i++) {
  const row = R[i];
  if (row.every(v => v === 0)) continue;
  for (let j = 0; j < azs.length; j++) {
    if (row[j] > 0) continue;
    for (let d = 1; d < azs.length; d++) {
      const a = row[(j + d) % azs.length], b = row[(j - d + azs.length) % azs.length];
      if (a > 0 || b > 0) { row[j] = Math.max(a, b); break; }
    }
  }
}
for (let j = 0; j < azs.length; j++) {
  let last = 0;
  for (let i = 0; i < hs.length; i++) { if (R[i][j] > 0) last = R[i][j]; else if (last > 0) R[i][j] = last; }
  last = 0;
  for (let i = hs.length - 1; i >= 0; i--) { if (R[i][j] > 0) last = R[i][j]; else if (last > 0) R[i][j] = last; }
}
for (let i = 0; i < hs.length; i += 6) {
  const row = R[i];
  console.log(`h ${hs[i].toFixed(3)}: floor radius min ${Math.min(...row).toFixed(3)} max ${Math.max(...row).toFixed(3)}`);
}
writeFileSync('/home/hatch/workspace/_afro-refit-20261110/work/floor-table.json', JSON.stringify({ hs, azs, R }));
console.log('wrote work/floor-table.json');
