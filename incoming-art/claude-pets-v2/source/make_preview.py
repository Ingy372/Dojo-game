"""Preview GIF for one v2 pet: python make_preview.py spirit-fox
Left: the pet as it is in the game today beside the new one, both next to the hero at game scale.
Right: the five animations (idle, walk, sit, happy jump, trick)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "..", "claude-fx-b15", "source"))
from preview_kit import hero
pet = sys.argv[1]
NEW = os.path.join(HERE, "..", "sprites", pet); OLD = os.path.join(ROOT, "incoming-art", "claude-pets", "sprites", pet)
J = json.load(open(os.path.join(NEW, f"pet-{pet}.json"))); S = J["frameWidth"]; AXN, AYN = J["anchor"]["x"], J["anchor"]["y"]
try: F = ImageFont.truetype("arialbd.ttf", 17)
except Exception: F = ImageFont.load_default()
GRASS = (112, 150, 96)
def sheet(d, name, anim): return Image.open(os.path.join(d, f"pet-{name}_pet_{anim}.png")).convert("RGBA")
A = {a: sheet(NEW, pet, a) for a in J["animations"]}
old = sheet(OLD, pet, "idle") if os.path.exists(OLD) else None
def fr(anim, t, d):
    info = J["animations"][anim]; n = info["frames"]; i = int(t * info["fps"])
    i = i % n if info["loop"] else min(i, n - 1)
    return A[anim].crop((i * S, d * S, i * S + S, d * S + S))
DIR = J["directions"].index("SE"); DS = J["directions"].index("S")
ANIMS = [("Idle", "idle", 99), ("Walk", "walk", 99), ("Sit", "sit", 99), ("Happy jump", "happy", 2.0), ("Trick", "trick", 3.0)]
CW, CH = 250, 270; LW = 560
frames = []
hero180 = [hero(i).resize((288, 360), Image.LANCZOS) for i in range(12)]
for k in range(120):
    t = k / 20
    im = Image.new("RGBA", (LW + CW * 5, CH + 34), GRASS + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, 30), fill=(40, 52, 40)); d.line((LW, 0, LW, im.height), fill=(40, 52, 40), width=3); d.line((LW // 2, 30, LW // 2, im.height), fill=(90, 124, 78), width=2)
    d.text((10, 6), "In the game now", fill=(235, 235, 225), font=F); d.text((LW // 2 + 10, 6), "New", fill=(255, 226, 120), font=F)
    for side in (0, 1):
        fx, fy = side * LW // 2 + 105, 34 + 232
        im.alpha_composite(hero180[int(t * 10) % 12], (fx - 144, fy - 308))
        px = fx + 120
        if side == 0 and old is not None:
            i = int(t * 10) % 12; o = old.crop((i * 96, 4 * 96, i * 96 + 96, 5 * 96)).resize((216, 216), Image.BILINEAR)
            im.alpha_composite(o, (px - 108, fy - int(76.8 * 2.25)))
        elif side == 1:
            im.alpha_composite(fr("idle", t, DS), (int(px - AXN), int(fy - AYN)))
    for c, (label, anim, period) in enumerate(ANIMS):
        tt = t if period == 99 else t % period
        f = fr(anim, tt, DIR)
        im.alpha_composite(f.crop((S // 2 - CW // 2, S - CH, S // 2 + CW // 2, S)), (LW + c * CW, 34))
        d.text((LW + c * CW + 10, 6), label, fill=(235, 235, 225), font=F)
    frames.append(im.convert("RGB"))
p = [f.convert("P", palette=Image.ADAPTIVE, colors=255) for f in frames]
out = os.path.join(HERE, "..", "preview", pet + ".gif")
p[0].save(out, save_all=True, append_images=p[1:], duration=50, loop=0)
frames[70].save(os.path.join(HERE, "..", "preview", pet + "-still.png"))
print(out)
