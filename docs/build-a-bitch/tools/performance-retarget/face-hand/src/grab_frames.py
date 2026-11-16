#!/usr/bin/env python3
"""grab_frames.py — screenshot a specific list of frames from a render_data
file (for proof beats), without a full capture pass.
Usage: python3 grab_frames.py <www_dir> <render_data.json> <out_dir> <f1,f2,...>
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capture as cap


def main():
    from playwright.sync_api import sync_playwright
    www, data_p, flist = sys.argv[1], sys.argv[2], sys.argv[4]
    outdir = os.path.abspath(sys.argv[3])  # serve() chdirs; pin the path first
    want = [int(x) for x in flist.split(',')]
    data = json.load(open(os.path.abspath(data_p)))
    frames = {f['i']: f for f in data['frames']}
    os.makedirs(outdir, exist_ok=True)
    cap.serve(www)
    with sync_playwright() as p:
        b, pg = cap.open_page(p)
        if data.get('cfg'):
            pg.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
        for i in want:
            pg.evaluate('(d)=>window.__applyFrame(d)', frames[i])
            pg.wait_for_timeout(120)
            pg.screenshot(path=os.path.join(outdir, 'f%04d.png' % i))
            print('grabbed', i, flush=True)
        b.close()


if __name__ == '__main__':
    main()
