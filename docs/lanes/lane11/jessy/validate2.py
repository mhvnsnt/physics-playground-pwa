# validate2: reuse validate_render but with decisive frames (walk mid-stride, sit, dance)
import re
src = open('lane11-work/scripts/validate_render.py').read()
src = src.replace('[("idle", 31), ("walk", 13), ("sit", 37), ("lie", 37)]',
                  '[("walk", 7), ("sit", 37), ("dance", 25), ("idle", 31)]')
open('lane11-work/jessy/validate_render2.py','w').write(src)
print('validate2 written')
