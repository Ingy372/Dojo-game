"""One moving picture of every v2 pet for Jay: python all_preview.py  ->  ../preview/all-pets.gif
Each pet stands, does its trick, sits, then does its happy jump."""
import json, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PETS = [("spirit-fox", "Spirit Fox"), ("red-panda", "Red Panda"), ("baby-dragon", "Baby Dragon"), ("lucky-koi", "Lucky Koi"), ("wise-owl", "Wise Owl"), ("little-turtle", "Little Turtle"),
        ("panda-cub", "Panda Cub (new)"), ("tiger-cub", "Tiger Cub (new)"), ("shiba-pup", "Shiba Pup (new)"), ("crane", "Crane (new)"), ("moon-rabbit", "Moon Rabbit (new)"), ("phoenix-chick", "Phoenix Chick (new, rare)")]
PETS = [p for p in PETS if os.path.exists(os.path.join(H, "sprites", p[0], f"pet-{p[0]}.json"))]
S, D, CW, CH = 288, 5, 230, 250
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 17); F2 = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14)
SEQ = [("idle", 1.2, "Standing"), ("trick", 3.9, "Trick (tap the pet)"), ("sit", 1.5, "Sitting"), ("happy", 1.1, "Happy jump")]
TOTAL = sum(d for _, d, _ in SEQ)
sheets = {}
def frame(pet, t):
    J = sheets.setdefault(pet, {"j": json.load(open(os.path.join(H, "sprites", pet, f"pet-{pet}.json")))})
    for a, dur, label in SEQ:
        if t < dur:
            info = J["j"]["animations"][a]
            if a == "trick" and t * info["fps"] >= info["frames"]: a, label = "idle", "Standing"; info = J["j"]["animations"][a]   # a short trick: stand for the rest of the slot
            n = info["frames"]; i = int(t * info["fps"]); i = i % n if info["loop"] else min(i, n - 1)
            im = J.setdefault(a, Image.open(os.path.join(H, "sprites", pet, f"pet-{pet}_pet_{a}.png")).convert("RGBA"))
            return im.crop((i * S, D * S, i * S + S, D * S + S)), label
        t -= dur
cols = 6 if len(PETS) > 6 else len(PETS); rows = (len(PETS) + cols - 1) // cols
frames = []
for k in range(int(TOTAL * 12)):
    t = k / 12
    im = Image.new("RGBA", (CW * cols, CH * rows), (112, 150, 96, 255)); d = ImageDraw.Draw(im)
    for i, (pet, name) in enumerate(PETS):
        x, y = (i % cols) * CW, (i // cols) * CH
        c, label = frame(pet, t)
        d.ellipse((x + CW / 2 - 46, y + 198, x + CW / 2 + 46, y + 222), fill=(84, 120, 74))
        im.alpha_composite(c, (x + CW // 2 - S // 2, y + 210 - int(S * 0.8)))
        d.rectangle((x, y, x + CW, y + 26), fill=(40, 52, 40)); d.text((x + 8, y + 3), name, font=F, fill=(255, 230, 160))
        d.text((x + 8, y + 30), label, font=F2, fill=(235, 245, 225))
    frames.append(im.convert("RGB").quantize(255, dither=Image.FLOYDSTEINBERG))
out = os.path.join(H, "preview", "all-pets.gif")
frames[0].save(out, save_all=True, append_images=frames[1:], duration=83, loop=0)
print(len(PETS), "pets", os.path.getsize(out) // 1024, "KB")
