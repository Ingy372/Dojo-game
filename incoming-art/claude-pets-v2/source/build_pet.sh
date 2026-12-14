#!/bin/bash
# Builds, renders and makes check sheets for one v2 pet:  bash source/build_pet.sh red-panda quad_pets [samples]
set -e
cd "$(dirname "$0")/.."; R="$(pwd -W 2>/dev/null || pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$B" -b -P source/$2.py -- --pet $1 --out "$R/source/blend/$1.blend" 2>&1 | grep -E "^PET|Error|Traceback|line [0-9]+" || true
test -f source/blend/$1.blend
"$B" -b source/blend/$1.blend -P ../tools/render_sprites.py -- --out "$R/sprites/$1" --name pet-$1 --size 288 --ortho 1.6 --anchor-y 0.8 --samples ${3:-24} 2>&1 | grep -E "Error|Traceback|NW done" | tail -1 || true
python source/big.py $1
