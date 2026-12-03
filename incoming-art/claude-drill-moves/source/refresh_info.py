"""Rewrites the notes, key frames, travel and other sprite_info fields of every drill and partner animation in a
rendered player-x.json from the .blend's actions, without re-rendering (the pictures are unchanged). Runs in Blender:

    blender -b incoming-art/claude-drill-moves/build/hero_drill_a.blend -P incoming-art/claude-drill-moves/source/refresh_info.py -- incoming-art/claude-drill-moves/sprites/body-a/player-a.json
"""
import bpy, json, sys
path = sys.argv[sys.argv.index("--") + 1]
meta = json.load(open(path))
KEEP = {"frames", "fps", "durationSec", "loop", "tags", "sheets"}
for name, info in meta["animations"].items():
    act = bpy.data.actions.get(name)
    if not act or "sprite_info" not in act:
        continue
    for k in [k for k in info if k not in KEEP]:
        del info[k]
    tags = {}
    for part in str(act.get("sprite_tags", "")).split(","):
        if ":" in part:
            k, v = part.split(":", 1); tags[k.strip()] = v.strip()
    info["tags"] = tags
    info.update(json.loads(act["sprite_info"]))
json.dump(meta, open(path, "w"), indent=2)
print("REFRESHED", path)
