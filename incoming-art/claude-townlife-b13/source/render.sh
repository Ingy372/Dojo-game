#!/bin/bash
# Rebuild batch B13 (run from anywhere): bash incoming-art/claude-townlife-b13/source/render.sh
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
H="$(cd "$(dirname "$0")/.." && pwd -W)"
T="$(cd "$(dirname "$0")/../../tools" && pwd -W)"
R="$(cd "$(dirname "$0")/../.." && pwd -W)"
"$B" -b -P "$H/source/build_b13.py" -- --out "$H/source/b13.blend"
rm -f "$H/sprites/static.json" "$H/sprites-2x/static.json"
"$B" -b "$H/source/b13.blend" -P "$T/render_static.py" -- --out "$H/sprites" --samples 32
"$B" -b "$H/source/b13.blend" -P "$T/render_static.py" -- --out "$H/sprites-2x" --ppt 160 --samples 32
# Sensei portrait badge from Jay's staff model (the Sensei the game already uses: StreetSmartsScene SENSEI_PACK = 'staff-jay')
"$B" -b "$R/claude-staff/source/staff_jay.blend" -P "$H/source/render_badge.py" -- --out "$H/source/parts"
python "$H/source/make_badge.py"
python "$H/source/make_preview.py"
