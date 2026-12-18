#!/bin/bash
# Script, voice, render, and gate one Elite lesson.
# Media stays in /home/claude/out/el-NN. This script does not send email and does not merge.
set -euo pipefail
id="${1:?usage: run_one.sh el-NN}"
root="$(cd "$(dirname "$0")/../.." && pwd)"
lesson="$root/course/elite-rebuild/lessons/${id}.json"
out="/home/claude/out/${id}"
python3 "$root/course/elite-rebuild/schema.py" "$lesson" --full
python3 "$root/course/elite-rebuild/voice_lesson.py" "$id" --lesson "$lesson" --out "$out"
python3 "$root/course/elite-rebuild/render.py" "$id" --lesson "$lesson" --out "$out"
python3 "$root/skills/video-production/quality-gate/cli.py" check \
  "$out/${id}.mp4" \
  --format elite-25 \
  --captions "$out/captions.vtt" \
  --transcript "$out/transcript.txt" \
  --out "$out/gate"
