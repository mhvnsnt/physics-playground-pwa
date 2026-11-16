#!/bin/bash
cd ~/workspace/model-measurements-work
run_vol() {
  label="$1"; src="$2"; slug="$3"
  echo "VOL $label" 
  timeout 600 ~/workspace/blender/blender-5.2.0-linux-x64/blender -b --python measure_vol.py -- "$src" "results/$slug.json" "$label" 2>&1 | grep -a -E "VOLUME_DONE|VOLUME_NO_RESULT|Error|Traceback" | head -5
  echo "  -> done $label"
}
run_vol "Qhala" "/home/hatch/workspace/bare-base-work/qhala/qhala_bare.blend" "qhala"
run_vol "Conduit" "/home/hatch/workspace/favorites-lane1/conduit/extract/Conduit Model.blend" "conduit"
run_vol "Melanie Hazelton" "/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend" "melanie-hazelton"
run_vol "Chun-li Summer" "/home/hatch/workspace/favorites-lane1/chunli-summer/extract/Chunli Summer .blend" "chun-li-summer"
run_vol "Wolf werewolf" "/home/hatch/workspace/hold-none-work/phone-glbs/wolf_werewolf_phone.glb" "wolf-werewolf"
run_vol "Menajerii" "/home/hatch/workspace/hold-none-work/src/Menajerii.glb" "menajerii"
run_vol "Pond" "/home/hatch/workspace/model-measurements-work/decoded/Pond.glb" "pond"
run_vol "Ryusan" "/home/hatch/workspace/model-measurements-work/decoded/Ryusan.glb" "ryusan"
run_vol "Tobi" "/home/hatch/workspace/model-measurements-work/decoded/Tobi.glb" "tobi"
run_vol "Megami" "/home/hatch/workspace/model-measurements-work/decoded/Megami.glb" "megami"
run_vol "Chatur" "/home/hatch/workspace/model-measurements-work/decoded/Chatur.glb" "chatur"
run_vol "Lae'zel FUTA" "/home/hatch/workspace/laezel-futa-work/Lae'zel FUTA.blend" "lae-zel-futa"
echo "VOL_DONE"
