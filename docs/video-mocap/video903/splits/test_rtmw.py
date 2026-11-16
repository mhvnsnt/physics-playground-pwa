import sys, time
sys.path.insert(0, '/home/hatch/workspace/video-mocap')
import cv2, numpy as np
t0 = time.time()
from rtmlib import Wholebody
wb = Wholebody(mode='balanced')
print(f'Wholebody init: {time.time()-t0:.1f}s', flush=True)
cap = cv2.VideoCapture('v903_h264.mp4')
cap.set(cv2.CAP_PROP_POS_FRAMES, 54)
ok, frame = cap.read()
print('frame read:', ok, frame.shape if ok else None, flush=True)
t1 = time.time()
kpts, scores = wb(frame)
print(f'infer: {time.time()-t1:.2f}s', flush=True)
print('kpts type:', type(kpts), 'len:', len(kpts) if hasattr(kpts,'__len__') else '?')
k = np.asarray(kpts); s = np.asarray(scores)
print('kpts shape:', k.shape, 'scores shape:', s.shape)
print('score>0.3 count:', int((s[0] > 0.3).sum()) if s.ndim == 2 else s.shape)
print('first person kpts[0][:17] (body):')
for i in range(17):
    print(f'  {i}: x={k[0][i][0]:.0f} y={k[0][i][1]:.0f} s={s[0][i]:.2f}')
print('feet 17-22:')
for i in range(17, 23):
    print(f'  {i}: x={k[0][i][0]:.0f} y={k[0][i][1]:.0f} s={s[0][i]:.2f}')
print('face 23-30 sample:', [(round(float(k[0][i][0]),0), round(float(k[0][i][1]),0), round(float(s[0][i]),2)) for i in range(23,31)])
print('hands L 91-95:', [(round(float(k[0][i][0]),0), round(float(k[0][i][1]),0), round(float(s[0][i]),2)) for i in range(91,96)])
print('hands R 112-116:', [(round(float(k[0][i][0]),0), round(float(k[0][i][1]),0), round(float(s[0][i]),2)) for i in range(112,117)])
