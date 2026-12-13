#!/bin/bash
# Rebuild batch B8 (run from anywhere): bash incoming-art/claude-street-b8/source/render.sh
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
H="$(cd "$(dirname "$0")/.." && pwd -W)"
T="$(cd "$(dirname "$0")/../../tools" && pwd -W)"
"$B" -b -P "$H/source/build_b8.py" -- --out "$H/source/b8.blend"
rm -f "$H/sprites/static.json"
"$B" -b "$H/source/b8.blend" -P "$T/render_static.py" -- --out "$H/sprites" ${ONLY:+--only $ONLY}
python "$H/source/make_preview.py"
