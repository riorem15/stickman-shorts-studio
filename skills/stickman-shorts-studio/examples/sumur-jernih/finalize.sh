#!/usr/bin/env bash
# Frames (Blender) -> mp4 -> Remotion composite -> loudness-mastered final
set -euo pipefail
ROOT="/c/Antigravity/Web/proyek video"
export PATH="/c/Users/<user>/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
cd "$ROOT/video-sumur"

echo "[1/3] encode Blender frames"
ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i "$ROOT/produksi/sumur/render/frames/f_%04d.jpg" \
  -frames:v 1440 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p public/render/sumur.mp4

echo "[2/3] remotion render"
npx remotion render Sumur "$ROOT/produksi/sumur/output/raw.mp4" --codec h264 --crf 16 --audio-bitrate 320k --log=error

echo "[3/3] master to -14 LUFS / -1.5 dBTP"
RAW="$ROOT/produksi/sumur/output/raw.mp4"
J=$(ffmpeg -hide_banner -i "$RAW" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
mi=$(echo "$J" | python -c "import sys,json;print(json.load(sys.stdin)['input_i'])")
mtp=$(echo "$J" | python -c "import sys,json;print(json.load(sys.stdin)['input_tp'])")
mlra=$(echo "$J" | python -c "import sys,json;print(json.load(sys.stdin)['input_lra'])")
mth=$(echo "$J" | python -c "import sys,json;print(json.load(sys.stdin)['input_thresh'])")
off=$(echo "$J" | python -c "import sys,json;print(json.load(sys.stdin)['target_offset'])")
ffmpeg -y -loglevel error -i "$RAW" -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$mi:measured_TP=$mtp:measured_LRA=$mlra:measured_thresh=$mth:offset=$off:linear=true,aresample=48000" \
  -c:a aac -b:a 320k -movflags +faststart "$ROOT/produksi/sumur/output/Sumur-Jernih.mp4"
echo "DONE -> produksi/sumur/output/Sumur-Jernih.mp4"
