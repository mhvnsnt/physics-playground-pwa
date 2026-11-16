import cv2, csv, sys, math, os
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

def run(path, out_csv, model):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    opts = mp_vision.PoseLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path=model), running_mode=mp_vision.RunningMode.VIDEO, num_poses=1, min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
    rows=[]
    with mp_vision.PoseLandmarker.create_from_options(opts) as lmker:
        i=0
        while True:
            ok, frame = cap.read()
            if not ok: break
            if i % 2 == 0:
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                ts = int(i/fps*1000)
                res = lmker.detect_for_video(mp_img, ts)
                r={"frame":i,"t":round(i/fps,3)}
                if res.pose_landmarks:
                    lm = res.pose_landmarks[0]
                    for name, idx in [("nose",0),("l_shoulder",11),("r_shoulder",12),("l_elbow",13),("r_elbow",14),("l_wrist",15),("r_wrist",16),("l_hip",23),("r_hip",24),("l_knee",25),("r_knee",26),("l_ankle",27),("r_ankle",28)]:
                        r[f"{name}_x"]=round(lm[idx].x,4); r[f"{name}_y"]=round(lm[idx].y,4); r[f"{name}_v"]=round(getattr(lm[idx],'visibility',1.0),3)
                    hx=(lm[23].x+lm[24].x)/2; hy=(lm[23].y+lm[24].y)/2
                    sx=(lm[11].x+lm[12].x)/2; sy=(lm[11].y+lm[12].y)/2
                    r["hip_cx"]=round(hx,4); r["hip_cy"]=round(hy,4); r["sh_cx"]=round(sx,4); r["sh_cy"]=round(sy,4)
                    r["torso_lean_deg"]=round(math.degrees(math.atan2(sx-hx, sy-hy)),1)
                    r["hip_width"]=round(abs(lm[23].x-lm[24].x),4)
                    r["sh_hip_dy"]=round(sy-hy,4)
                    r["detected"]=1
                else:
                    r["detected"]=0
                rows.append(r)
            i+=1
    cap.release()
    keys=["frame","t","detected","nose_x","nose_y","l_shoulder_x","l_shoulder_y","r_shoulder_x","r_shoulder_y","l_hip_x","l_hip_y","r_hip_x","r_hip_y","l_knee_x","l_knee_y","r_knee_x","r_knee_y","l_ankle_x","l_ankle_y","r_ankle_x","r_ankle_y","hip_cx","hip_cy","sh_cx","sh_cy","torso_lean_deg","hip_width","sh_hip_dy"]
    with open(out_csv,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=keys,extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    det=sum(1 for r in rows if r.get("detected")==1)
    print(f"{path}: sampled={len(rows)} detected={det} ({det/max(len(rows),1)*100:.1f}%) fps={fps}")
    return rows

if __name__=="__main__":
    model=os.path.join(os.path.dirname(os.path.abspath(__file__)),"pose_landmarker.task")
    for p in sys.argv[1:]:
        base=os.path.splitext(os.path.basename(p))[0]
        run(p, os.path.join(os.path.dirname(p), base+"_pose.csv"), model)
