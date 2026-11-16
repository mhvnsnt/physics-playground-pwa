# 60 fps pipeline proof (synthetic clip, 2026-11-04)
- Generated: ffmpeg lavfi testsrc2, 640x360, rate=60, duration=5s, H.264.
- ffprobe: r_frame_rate=60/1, avg_frame_rate=60/1, nb_frames=300, duration=5.000000.
- Extraction: ffmpeg -i test60.mp4 -vf fps=60 frame_%04d.png -> 300 PNGs.
- Result: 300 frames = 5s x 60fps exactly. Pipeline samples every frame at source fps; it is NOT stills sampling.
- Real-video form: yt-dlp -f 'bestvideo[height<=1080][fps=60]/bestvideo[fps=60]/best' (60fps format first), then the same fps=60 extraction, then per-frame MediaPipe tracking. If a source is 30fps, fps=60 extraction would duplicate frames, not create motion — always check ffprobe r_frame_rate first and track at the SOURCE fps.
- AV1 caveat (from video 134 job): OpenCV returned 0 frames on an AV1 original; convert to H.264 first (ffmpeg -c:v libx264) before tracking.
