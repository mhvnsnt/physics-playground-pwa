#!/bin/bash
# ffprobe each mp4 in mp4_list.txt, one JSON line per file: path \t json
probe_one() {
  f="$1"
  j=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,codec_name -show_entries format=duration -of json "$f" 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); s=d.get('streams',[{}])[0]; fr=s.get('r_frame_rate','30/1'); a,b=fr.split('/'); fps=float(a)/float(b) if float(b) else 30.0; dur=float(d.get('format',{}).get('duration',0) or 0); nb=s.get('nb_frames'); frames=int(nb) if nb and str(nb).isdigit() else (round(dur*fps) if dur else None); print(json.dumps({'w':s.get('width'),'h':s.get('height'),'fps':fps,'frames':frames,'dur':dur,'codec':s.get('codec_name')}))" 2>/dev/null)
  echo -e "$f\t$j"
}
export -f probe_one
xargs -a mp4_list.txt -P 8 -I{} bash -c 'probe_one "$@"' _ {} > probe_raw.txt
