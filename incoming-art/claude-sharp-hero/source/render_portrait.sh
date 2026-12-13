#!/bin/bash
# Sensei's portrait for Street Smarts: Jay's staff model (claude-staff/source/staff_jay.blend, unchanged) as a
# head-and-shoulders bust facing the camera, same camera angle (35 degrees) and shading as the game, 384 x 384.
#   npc_idle      12 frames, 6 fps (the same breathing as the game sprite)
#   portrait_talk 24 frames, 12 fps (the same breathing at half speed, the mouth opening and closing)
# Usage (repository root): bash incoming-art/claude-sharp-hero/source/render_portrait.sh
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
O=incoming-art/claude-sharp-hero
W=$(cygpath -w "$PWD")
"$B" -b incoming-art/claude-staff/source/staff_jay.blend -P $O/source/build_portrait.py -- --save "$W/$O/source/staff_jay_portrait.blend" | grep PORTRAIT_BUILT
# --ortho 0.95 tiles across the frame; --anchor-y 1.672 puts the feet far below the frame so the chest-to-hair bust fills it
"$B" -b $O/source/staff_jay_portrait.blend -P incoming-art/tools/render_sprites.py -- --out "$W/$O/portrait-jay" --name sensei-jay \
  --size 384 --ortho 0.95 --anchor-y 1.672 --anims npc_idle,portrait_talk --directions S | grep finished
echo PORTRAIT_RENDERED
