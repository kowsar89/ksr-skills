#!/usr/bin/env bash
# Extract timestamped frames (video only) and a transcript of boosted speech from an audio or video file.
# Usage: run.sh <file> [--start SECONDS] [--end SECONDS] [--every SECONDS]
set -euo pipefail

SCRIPTS=$(cd "$(dirname "$0")" && pwd)
DATA=${XDG_DATA_HOME:-$HOME/.local/share}/ksr-audio-video
MODEL=${KSR_AUDIO_VIDEO_MODEL:-medium}

die() { echo "run: $*" >&2; exit 1; }
[[ $# -ge 1 && -f $1 ]] || die "usage: run.sh <file> [--start SECONDS] [--end SECONDS] [--every SECONDS]"
bash "$SCRIPTS/check.sh" >/dev/null || { bash "$SCRIPTS/check.sh"; exit 1; }

FILE=$1; shift
DURATION=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FILE")
START=0 END=${DURATION%.*} EVERY=
while [[ $# -gt 0 ]]; do
  case $1 in
    --start) START=$2 ;;
    --end) END=$2 ;;
    --every) EVERY=$2 ;;
    *) die "unknown option $1" ;;
  esac
  shift 2
done
(( END > START )) || die "--end must be after --start"
EVERY=${EVERY:-$(( (END - START + 29) / 30 ))}

OUT=$(mktemp -d "${TMPDIR:-/tmp}/ksr-audio-video.XXXXXX")
echo "file: $FILE (${DURATION%.*}s), showing ${START}s-${END}s"
echo "output: $OUT"

# "V" skips attached pictures, such as the cover art of an MP3.
if [[ -z $(ffprobe -v error -select_streams V -show_entries stream=index -of csv=p=0 "$FILE") ]]; then
  echo "frames: none, the file is audio only"
else
  echo "frames, one every ${EVERY}s:"
  for (( t = START; t <= END; t += EVERY )); do
    frame=$OUT/frame-$(printf %04d "$t")s.jpg
    ffmpeg -v error -ss "$t" -i "$FILE" -frames:v 1 -vf "scale='min(1280,iw)':-2" "$frame"
    [[ -f $frame ]] && echo "  $frame"
  done
fi

if [[ -z $(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$FILE") ]]; then
  echo "transcript: the file has no audio"
  exit 0
fi
# Quiet narration is common in screen recordings: filter to the speech band, then normalise loudness.
ffmpeg -v error -ss "$START" -to "$END" -i "$FILE" -vn -ac 1 -ar 16000 \
  -af "highpass=f=80,lowpass=f=8000,loudnorm=I=-16:TP=-1.5" "$OUT/speech.wav"
"$DATA/venv/bin/python" -I "$SCRIPTS/transcribe.py" "$OUT/speech.wav" "$MODEL" "$DATA/models" "$START" > "$OUT/transcript.txt"
echo "transcript ($OUT/transcript.txt):"
if [[ -s $OUT/transcript.txt ]]; then cat "$OUT/transcript.txt"; else echo "  no speech found"; fi
