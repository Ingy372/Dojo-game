#!/bin/bash
# Sharp hero for the big screens (Dec 12 audit: the hero drawn large looks soft on phones).
# Re-renders the sets behind the "player-*-big" and "player-*-turn" packs at TWICE the resolution of the current
# hero v3 sheets (--size 384 --height 480, was 192 x 240), same models, camera, anchor (0.856), layers, faces, hairs,
# plus the skins (outfits, hats, backs) for both sets so a hero wearing one no longer falls back to the room pack.
#   big  = idle, bow, celebrate facing the camera (S)       turn = idle in all 8 directions
# Usage (repository root): bash incoming-art/claude-sharp-hero/source/render_sharp_hero.sh [a|b ...]
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
S=incoming-art/claude-hero-v2/source
O=incoming-art/claude-sharp-hero
W=$(cygpath -w "$PWD")
R="--size 384 --height 480 --anchor-y 0.856"
skin_layers() { "$B" -b $S/player_hero2_skins_$1.blend --python-expr "import bpy;print('LAYERS='+','.join(c.name[2:] for c in bpy.data.collections if c.get('sprite_group') in ('outfit','hat','back')))" 2>/dev/null | grep '^LAYERS=' | cut -d= -f2; }

body() {
  local BODY=$1 L
  L=$(skin_layers $BODY)
  "$B" -b $S/player_hero2_$BODY.blend -P incoming-art/tools/render_sprites.py -- --out "$W/$O/sprites-big-2x/body-$BODY" --name player-$BODY $R --anims idle,bow,celebrate --directions S > "$W/$O/source/log-big-$BODY.txt" 2>&1
  echo "BIG_DONE $BODY"
  "$B" -b $S/player_hero2_skins_$BODY.blend -P incoming-art/tools/render_sprites.py -- --out "$W/$O/sprites-big-skins-2x/body-$BODY" --name player-$BODY $R --anims idle,bow,celebrate --directions S --layers "$L" > "$W/$O/source/log-big-skins-$BODY.txt" 2>&1
  echo "BIG_SKINS_DONE $BODY"
  "$B" -b $S/player_hero2_$BODY.blend -P incoming-art/tools/render_sprites.py -- --out "$W/$O/sprites-turn-2x/body-$BODY" --name player-$BODY $R --anims idle > "$W/$O/source/log-turn-$BODY.txt" 2>&1
  echo "TURN_DONE $BODY"
  "$B" -b $S/player_hero2_skins_$BODY.blend -P incoming-art/tools/render_sprites.py -- --out "$W/$O/sprites-turn-skins-2x/body-$BODY" --name player-$BODY $R --anims idle --layers "$L" > "$W/$O/source/log-turn-skins-$BODY.txt" 2>&1
  echo "TURN_SKINS_DONE $BODY"
}
BODIES=${*:-a b}
for BODY in $BODIES; do body $BODY & done
wait
echo SHARP_HERO_RENDERED
