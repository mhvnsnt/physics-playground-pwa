#!/usr/bin/env python3
"""encode.py — build the proof videos from captured frames.

Side-by-side: source (left, scaled to 540x960) + Adri render (right),
same timing, 30 fps. Source frames are 1-indexed (src_0001..src_0391),
Adri frames 0-indexed (f0000..f0390): Adri frame i pairs with src_{i+1}.
Also encodes the solo Adri render.

Usage: python3 encode.py <adri_frames_dir> <source_frames_dir> <out_sbs.mp4> <out_solo.mp4>
"""
import os, subprocess, sys

def main():
    adri_dir, src_dir, out_sbs, out_solo = sys.argv[1:5]
    # solo first (input pattern is the Adri frames directly)
    subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i',
                    os.path.join(adri_dir, 'f%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                    out_solo], check=True, capture_output=True)
    # side-by-side via a generated concat of paired frames is overkill;
    # use two inputs with an offset: source input starts at frame 1 by
    # selecting the pattern with -start_number 1.
    subprocess.run(['ffmpeg', '-y',
                    '-framerate', '30', '-start_number', '1', '-i',
                    os.path.join(src_dir, 'src_%04d.png'),
                    '-framerate', '30', '-i',
                    os.path.join(adri_dir, 'f%04d.png'),
                    '-filter_complex',
                    '[0:v]scale=540:960[src];[1:v]scale=540:960[adr];[src][adr]hstack=inputs=2[v]',
                    '-map', '[v]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-crf', '18', '-shortest', out_sbs],
                   check=True, capture_output=True)
    print('wrote', out_sbs, 'and', out_solo)

if __name__ == '__main__':
    main()
