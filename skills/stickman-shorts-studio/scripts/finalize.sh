#!/usr/bin/env bash
# Blender frames -> mp4 -> Remotion composite -> loudness-mastered final MP4
#   ROOT="/c/path/proyek video" SLUG=sumur FRAMES=1440 OUT_NAME=Sumur-Jernih bash finalize.sh
# env:
#   ROOT      project folder that holds produksi/<slug>/ and video-<slug>/   (default: current dir)
#   SLUG      production slug                                                  (required)
#   FRAMES    total frames (= DURATION in data.ts)                             (required)
#   OUT_NAME  final file name without .mp4                                     (default: $SLUG)
#   COMP      Remotion composition id                                          (default: Short)
#   REMOTION  Remotion project folder                                          (default: $ROOT/video-$SLUG)
#   FFMPEG_BIN folder with ffmpeg.exe if it is not on PATH
set -euo pipefail
ROOT="${ROOT:-$(pwd)}"
: "${SLUG:?set SLUG}"
: "${FRAMES:?set FRAMES}"
OUT_NAME="${OUT_NAME:-$SLUG}"
COMP="${COMP:-Short}"
REMOTION="${REMOTION:-$ROOT/video-$SLUG}"
[ -n "${FFMPEG_BIN:-}" ] && export PATH="$FFMPEG_BIN:$PATH"
PROD="$ROOT/produksi/$SLUG"
mkdir -p "$PROD/output" "$REMOTION/public/render"

n=$(ls "$PROD/render/frames" | grep -c '^f_[0-9]*\.jpg$' || true)
[ "$n" -ge "$FRAMES" ] || { echo "only $n/$FRAMES frames in $PROD/render/frames"; exit 1; }

echo "[1/3] encode Blender frames ($FRAMES)"
ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i "$PROD/render/frames/f_%04d.jpg" \
  -frames:v "$FRAMES" -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p "$REMOTION/public/render/video.mp4"

echo "[2/3] remotion render ($COMP)"
cd "$REMOTION"
npx remotion render "$COMP" "$PROD/output/raw.mp4" --codec h264 --crf 16 --audio-bitrate 320k --log=error

echo "[3/3] master to -14 LUFS / -1.5 dBTP"
RAW="$PROD/output/raw.mp4"
J=$(ffmpeg -hide_banner -i "$RAW" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { echo "$J" | python -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -loglevel error -i "$RAW" -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,aresample=48000" \
  -c:a aac -b:a 320k -movflags +faststart "$PROD/output/$OUT_NAME.mp4"
ffmpeg -hide_banner -i "$PROD/output/$OUT_NAME.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E "I:|Peak:" || true
echo "DONE -> $PROD/output/$OUT_NAME.mp4"
