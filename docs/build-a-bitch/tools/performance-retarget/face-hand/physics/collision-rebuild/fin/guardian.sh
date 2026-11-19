#!/usr/bin/env bash
# guardian.sh — relaunches ONLY dead solvers on their unfinished frames.
# New pids are appended to fin/pids.txt as NAME=PID; later passes check
# the recorded pid first (PIDFILE below) so a relaunched worker is never
# double-launched.
# NEVER kills anything. Each pass6 worker is re-issued with its FULL
# original frame list; pass6.py skips cached frames, so a relaunch
# resumes exactly where the dead worker stopped.
W=~/workspace/_mouth-tongue-physics-20261109/work
cd $W
alive() { kill -0 $1 2>/dev/null; }
PIDFILE=$W/fin/pids.txt
touch $PIDFILE
recpid() { grep "^$1=" $PIDFILE | tail -1 | cut -d= -f2; }
setpid() { echo "$1=$2" >> $PIDFILE; }
anypass6() { pgrep -f "pass6.py.*$1" > /dev/null; }
# tile era: once tiles have launched, the w-phase is closed
FIN_TILES_ACTIVE=""
for tk in 0 1 2 3 4 5 6 7; do
  if [ -f probes/pass6_cache_t$tk.json ] || pgrep -f "pass6_cache_t$tk" > /dev/null; then
    FIN_TILES_ACTIVE=1
  fi
done
# gaze
GP=$(recpid gaze); GP=${GP:-5588}
if ! alive $GP && [ ! -f probes/gaze_report.json ]; then
  nohup python3 src2/solve_gaze.py render_data_physics.json probes/render_data_gaze_tmp.json probes/gaze_report.json >> probes/gaze_solve.log 2>&1 &
  setpid gaze $!; echo "relaunched gaze $!"
fi
# cheek
CP=$(recpid cheek); CP=${CP:-20950}
if ! alive $CP && [ ! -f probes/cheek_report.json ]; then
  nohup python3 src2/solve_cheek.py render_data_physics.json probes/render_data_cheek_tmp.json probes/cheek_report.json >> probes/cheek_solve.log 2>&1 &
  setpid cheek $!; echo "relaunched cheek $!"
fi
# pass6 workers: pid -> "cache out log frames..."
w() {
  if [ -n "$FIN_TILES_ACTIVE" ]; then return; fi
  RP=$(recpid w$2); RP=${RP:-$1}
  if anypass6 "$(basename $2)"; then return; fi
  if ! alive $RP && python3 -c "
import json,sys
want=set(int(x) for x in '''$5'''.split())
have=set()
import os
if os.path.exists('$2'):
    have=set(int(k) for k in json.load(open('$2')))
sys.exit(0 if want-have else 1)"; then
    PASS6_OWN=w nohup python3 src2/pass6.py render_data_physics.json $3 $2 $5 >> $4 2>&1 &
    echo "relaunched worker($2) $!"
  fi
}
w 3728 probes/pass6_cache.json render_data_rebuilt6.json probes/pass6_sweep.log ""
w 19124 probes/pass6_cache_w1.json probes/rebuilt_w1.json probes/pass6_w1.log "244 300 324"
w 19192 probes/pass6_cache_w2.json probes/rebuilt_w2.json probes/pass6_w2.log "210 211 212 213 214 215 216 217 218 219 220"
w 20630 probes/pass6_cache_w3.json probes/rebuilt_w3.json probes/pass6_w3.log "166 167 168 169 180 181 182 183 184 185 186 187 207 208 209"
w 20669 probes/pass6_cache_w4.json probes/rebuilt_w4.json probes/pass6_w4.log "221 222 223 224 225 226 227 228 229 230 231 232 233 234 235 236 237 238 239 240 241 242 243"
w 20686 probes/pass6_cache_w5.json probes/rebuilt_w5.json probes/pass6_w5.log "245 246 247 248 249 250 251 252 253 254 255 256 257 258 259 260 261 262 263 264 265 266 267 268 269 270 271 272 273 274 275 276 277 278 279 280 281 282 283 284 285 286 287 288 289 290 291 292 293 294 295 296 297 298 299"
w 20705 probes/pass6_cache_w6.json probes/rebuilt_w6.json probes/pass6_w6.log "301 302 303 304 305 306 307 308 309 310 311 312 313 314 315 316 317 318 319 320 321 322 323 325 326 327 328 329 330 331 332 333 334 335 336 337 338 339 340 341 342 343 344 345 346 347 348 349 350"
echo "guardian pass done $(date -u +%H:%M:%S)"
