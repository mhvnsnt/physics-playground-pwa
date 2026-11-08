#!/bin/bash
# FB 15-link batch, links 4-15. One at a time. Tries given URL, then reel URL, then mobile watch.
cd ~/workspace/video-mocap || exit 1
declare -a ITEMS=(
"378|https://www.facebook.com/share/r/1DSMNRjxjt/"
"379|https://www.facebook.com/share/v/14vnLatrUf2/"
"380|https://www.facebook.com/share/r/1CJD3i25o6/"
"381|https://www.facebook.com/share/r/1ETRcTJCHA/"
"382|https://www.facebook.com/share/r/1CVbFBADy3/"
"383|https://www.facebook.com/share/r/1DtpbERPqZ/"
"384|https://www.facebook.com/share/r/14yohSiZr3u/"
"385|https://www.facebook.com/share/r/1EjGa16P4Q/"
"386|https://www.facebook.com/reel/4906840122883481"
"387|https://www.facebook.com/share/r/1CG2onGcaX/"
"388|https://www.facebook.com/reel/1092520250427696"
"389|https://www.facebook.com/reel/1800611914686298"
)
for item in "${ITEMS[@]}"; do
  num="${item%%|*}"; url="${item#*|}"
  mkdir -p "video$num"
  echo "Claimed by FB 15-link batch (batch15): $url — Assigned video$num." > "video$num/CLAIM.txt"
  echo "=== video$num $url ===" | tee -a batch15/download_rest.log
  ( cd "video$num" && python3 -m yt_dlp --no-playlist -o "v$num.%(ext)s" "$url" 2>&1 | tail -12 ) | tee -a batch15/download_rest.log
  if ! ls "video$num"/v$num.* >/dev/null 2>&1; then
    reel=$(grep -o "reel/[0-9]*" batch15/download_rest.log | tail -1 | cut -d/ -f2)
    if [ -z "$reel" ]; then reel=$(echo "$url" | grep -o "reel/[0-9]*" | cut -d/ -f2); fi
    if [ -n "$reel" ]; then
      echo "--- video$num fallback reel $reel ---" | tee -a batch15/download_rest.log
      ( cd "video$num" && python3 -m yt_dlp --no-playlist -o "v$num.%(ext)s" "https://www.facebook.com/reel/$reel/" 2>&1 | tail -4 ) | tee -a batch15/download_rest.log
    fi
  fi
  if ! ls "video$num"/v$num.* >/dev/null 2>&1; then
    reel=$(grep -o "reel/[0-9]*" batch15/download_rest.log | tail -1 | cut -d/ -f2)
    if [ -z "$reel" ]; then reel=$(echo "$url" | grep -o "reel/[0-9]*" | cut -d/ -f2); fi
    if [ -n "$reel" ]; then
      echo "--- video$num fallback mobile $reel ---" | tee -a batch15/download_rest.log
      ( cd "video$num" && python3 -m yt_dlp --no-playlist -o "v$num.%(ext)s" "https://m.facebook.com/watch/?v=$reel" 2>&1 | tail -4 ) | tee -a batch15/download_rest.log
    fi
  fi
  ls "video$num"/v$num.* 2>/dev/null | tee -a batch15/download_rest.log
done
echo "DOWNLOAD PASS DONE" | tee -a batch15/download_rest.log
