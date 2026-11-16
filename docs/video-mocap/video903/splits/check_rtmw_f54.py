import sys
sys.path.insert(0, '/home/hatch/workspace/video-mocap')
import cv2, numpy as np
from rtmlib import Wholebody
wb = Wholebody(mode='balanced')
cap = cv2.VideoCapture('v903_h264.mp4')
cap.set(cv2.CAP_PROP_POS_FRAMES, 54)
ok, frame = cap.read()
kpts, scores = wb(frame)
k = np.asarray(kpts[0]); s = np.asarray(scores[0])
BONES = [(0,1),(0,2),(1,3),(2,4),(5,6),(5,7),(7,9),(6,8),(8,10),(5,11),(6,12),(11,12),(11,13),(13,15),(12,14),(14,16),(15,17),(15,19),(16,20),(16,22),(17,19),(20,22)]
for a,b in BONES:
    if s[a] >= 0.3 and s[b] >= 0.3:
        cv2.line(frame, (int(k[a][0]),int(k[a][1])), (int(k[b][0]),int(k[b][1])), (0,255,0), 4)
for i in range(133):
    if s[i] >= 0.3:
        c = (0,0,255) if i < 23 else ((255,0,0) if i < 91 else (255,255,0))
        cv2.circle(frame, (int(k[i][0]),int(k[i][1])), 6, c, -1)
cv2.imwrite('splits/probe/rtmw_f54_overlay.png', frame)
print('wrote splits/probe/rtmw_f54_overlay.png')
