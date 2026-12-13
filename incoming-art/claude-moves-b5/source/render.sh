#!/bin/bash
# Rebuild batch B5 (run from anywhere): bash incoming-art/claude-moves-b5/source/render.sh
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
H="$(cd "$(dirname "$0")/.." && pwd -W)"
T="$(cd "$(dirname "$0")/../../tools" && pwd -W)"
"$B" -b -P "$H/source/build_b5.py" -- --out "$H/source/b5.blend"
rm -f "$H/sprites/static.json"
"$B" -b "$H/source/b5.blend" -P "$T/render_static.py" -- --out "$H/sprites" ${ONLY:+--only $ONLY}
python "$H/source/make_preview.py"
