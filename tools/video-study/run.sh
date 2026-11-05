#!/bin/bash
# run.sh - study.py launcher with this VM's quirks pre-applied.
#
#  1. /tmp is a tiny tmpfs that runs at 100% full -> TMPDIR points at a
#     scratch dir on the main disk (override with VIDEO_STUDY_TMP).
#  2. no_proxy contains IPv6 literals that crash httpx/huggingface_hub ->
#     they are stripped here.
#  3. MediaPipe's native lib needs libEGL.so.1 / libGLESv2.so.2, which this
#     VM lacks system-wide. If the extracted GLvnd+Mesa tree from the
#     video-study build dir exists, it is put on LD_LIBRARY_PATH with the
#     surfaceless EGL platform (override with VIDEO_STUDY_EGL_LIB).
#
# Usage: ./run.sh --video /path/to.mp4 --id v7 --stage all
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
BUILD=${VIDEO_STUDY_BUILD:-$HOME/workspace/video-study-build}
PY=${VIDEO_STUDY_PYTHON:-$BUILD/venv/bin/python}
[ -x "$PY" ] || PY=python3
export TMPDIR=${VIDEO_STUDY_TMP:-$BUILD/.worktmp}
mkdir -p "$TMPDIR"
if [ -n "$no_proxy" ]; then
  export no_proxy=$(echo "$no_proxy" | tr ',' '\n' | grep -v '::' | paste -sd,)
  export NO_PROXY=$no_proxy
fi
EGL_LIB=${VIDEO_STUDY_EGL_LIB:-$BUILD/egl-root/usr/lib/x86_64-linux-gnu}
if [ -d "$EGL_LIB" ]; then
  export LD_LIBRARY_PATH=$EGL_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
  export __EGL_VENDOR_LIBRARY_DIRS=$BUILD/egl-root/usr/share/glvnd/egl_vendor.d:/usr/share/glvnd/egl_vendor.d
  export EGL_PLATFORM=${EGL_PLATFORM:-surfaceless}
  export LIBGL_ALWAYS_SOFTWARE=1
fi
export HF_HOME=${HF_HOME:-$BUILD/hf}
exec "$PY" "$HERE/study.py" "$@"
