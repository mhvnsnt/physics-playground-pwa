import json, subprocess, os, sys
OUT='/home/hatch/workspace/favorites-boot-work/test'
FILES=["styles.css","manifest.json","icons/icon-192.svg","icons/icon-512.svg","icons/apple-touch-icon.svg",
"local-models.js",
"lab/core/rig.js","lab/core/model-prep.js","lab/core/model-restore.js","lab/core/xpbd.js","lab/core/moveset.js","lab/core/capture.js","lab/core/rapier-loader.js","lab/core/face.js","lab/core/face-landmarker.js","lab/core/humanoid.js","lab/core/fight-ai.js",
"lab/lab-jiggle.js","lab/lab-softbody.js","lab/lab-fluid.js","lab/lab-ragdoll.js","lab/lab-face.js","lab/lab-morph.js","lab/lab-inspect.js","lab/lab-rig.js","lab/lab-moveset.js","lab/lab-fight.js","lab/lab-capture.js","lab/lab-funnel.js","lab/lab-autonomic.js","lab/lab-collection.js","lab/lab-touch.js","lab/lab-save.js","lab/lab-rapier-bridge.js","lab/lab-exertion.js","lab/lab-bulge.js","lab/lab-glbimport.js","lab/lab-biomech.js","lab/lab-original-viewer.js","lab/lab-mocap.js","lab/lab-faceparams.js","lab/lab-showcase.js","lab/lab-videodownloader.js",
"content/props-data.js","content/scenes-data.js",
"vendor/matter-js/matter.min.js","vendor/hammerjs/hammer.min.js","vendor/marked/marked.min.js","vendor/three/three.min.js","vendor/three/fflate.min.js","vendor/three/FBXLoader.js","vendor/three/GLTFLoader.js","vendor/three/RGBELoader.js","vendor/three/meshopt_decoder.mjs","vendor/three/OrbitControls.js","vendor/zzfx/ZzFX.js","vendor/lil-gui/lil-gui.umd.min.js","vendor/lil-gui/lil-gui.min.css"]
for f in FILES:
    dst=os.path.join(OUT,f)
    if os.path.exists(dst) and os.path.getsize(dst)>0:
        print('skip',f); continue
    for attempt in (1,2):
        try:
            r=subprocess.run(['/opt/hatch/bin/github','call-read-tool','--name','get_file_contents','--arguments-json',json.dumps({"owner":"mhvnsnt","repo":"physics-playground-pwa","path":f})],capture_output=True,text=True,timeout=120)
            j=json.loads(r.stdout)
            txt=j['result']['content'][1]['resource']['text']
            os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,'w').write(txt)
            print('ok',f,len(txt)); break
        except Exception as e:
            print('FAIL',f,attempt,str(e)[:200])
