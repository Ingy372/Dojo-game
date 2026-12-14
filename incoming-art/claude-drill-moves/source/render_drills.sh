#!/bin/bash
# Renders drill animations at the Hero v3 size (1.5x: 192 x 240, feet at 0.856) for body a and/or b, several Blender
# copies at once (one group of animations each), into build/parts/, then merges them into sprites/body-<x>/.
#   bash incoming-art/claude-drill-moves/source/render_drills.sh "a b" hero|partner [anim,anim,...]
# From the repository root. The .blend files come from make_drill_moves.py (see the README).
set -e
. incoming-art/claude-drill-moves/source/env.sh
BODIES=${1:-"a b"}; KIND=${2:-hero}; ONLY=$3
JOBS=${JOBS:-8}
BASE="body,skin,gi,belt,belt-sheen,belt-center,belt-center-edge,belt-rim,belt-tape1-edge,belt-tape1,belt-tape2-edge,belt-tape2,prop-broom,prop-rag,face-01,face-02,face-03,face-04,face-05,face-06"
HAIR=$(python -c "print(','.join('hair-%02d'%i for i in range(1,19)))")
LAYERS="$BASE,$HAIR"
[ "$KIND" = partner ] && LAYERS="$LAYERS,prop-stick"
if [ -n "$ONLY" ]; then ANIMS=$ONLY; else
  ANIMS=$("$B" -b $D/build/hero_drill_a.blend --python-expr "import bpy;print('ANIMS='+','.join(a.name for a in bpy.data.actions if a.name.startswith('${KIND/hero/drill}_')))" 2>/dev/null | grep '^ANIMS=' | cut -d= -f2)
fi
for X in $BODIES; do
  IFS=, read -ra A <<< "$ANIMS"
  for ((j=0; j<JOBS; j++)); do
    G=""; for ((i=j; i<${#A[@]}; i+=JOBS)); do G="$G,${A[$i]}"; done; G=${G#,}
    [ -z "$G" ] && continue
    "$B" -b $D/build/hero_drill_$X.blend -P incoming-art/tools/render_sprites.py -- --out "$W/$D/build/parts/body-$X/$KIND-$j" --name player-$X \
      --size 192 --height 240 --anchor-y 0.856 --anims "$G" --layers "$LAYERS" > "$W/$D/build/parts/log-$X-$KIND-$j.txt" 2>&1 &
  done
  wait
  python $D/source/merge_parts.py $D/build/parts/body-$X $D/sprites/body-$X player-$X
  echo "RENDERED body-$X $KIND"
done
