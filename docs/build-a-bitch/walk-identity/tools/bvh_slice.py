#!/usr/bin/env python3
"""Slice a frame window out of a BVH into a standalone BVH (Stream C).
No re-sampling, no edits: the window's frames are copied verbatim, only the
Frames: count is rewritten. Used to cut the ranked best window per take
(e.g. walk3_subject2 [3180,3360]) for the W11 retarget pipeline.
Usage: bvh_slice.py <in.bvh> <start> <end> <out.bvh>
"""
import sys

def main():
    src, s, e, dst = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    lines = open(src).read().splitlines()
    mi = next(i for i, t in enumerate(lines) if t.strip() == 'MOTION')
    header = lines[:mi + 1]
    rest = lines[mi + 1:]
    frames_line = next(i for i, t in enumerate(rest) if t.startswith('Frames:'))
    ft_line = next(i for i, t in enumerate(rest) if t.startswith('Frame Time:'))
    motion = rest[ft_line + 1:]
    motion = [m for m in motion if m.strip()]
    assert 0 <= s < e <= len(motion), f'window [{s},{e}) outside {len(motion)} frames'
    out = header + [f'Frames: {e - s}', rest[ft_line]] + motion[s:e]
    open(dst, 'w').write('\n'.join(out) + '\n')
    print(f'wrote {dst}: frames {s}-{e} ({e - s} frames) from {src}')

if __name__ == '__main__':
    main()
