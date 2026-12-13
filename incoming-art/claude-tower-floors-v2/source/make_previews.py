"""
Previews for the Tower floor kits v2: the tutorial Tower Path and a White-belt Tower room, laid out tile by tile
exactly as apps/client/src/scenes/GameScene.ts lays them out (drawTowerPath / drawRoom: same tile picks from the
same position hash, same anchors, same draw order), shown at the game's phone view (844 x 390 landscape, 6.75 rows).

    python incoming-art/claude-tower-floors-v2/source/make_previews.py

Writes preview/*.png and *.gif. The red circles are drawn here the way the game draws its warning circle
(GameScene: fill 0.16, edge 0.9, inner fill 0.4), to check they stay easy to read; they are not assets.
"""
import json, os, math
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.normpath(os.path.join(HERE, ".."))
ART = os.path.normpath(os.path.join(V2, ".."))
REPO = os.path.normpath(os.path.join(ART, ".."))
OUT = os.path.join(V2, "preview")
SHOT = os.path.join(OUT, "tutorial-before-in-game.jpg")      # Jay's phone screenshot of the first Tower run (Dec 12)
T = 80                      # composing at the render size (80 px per tile)
VIEW_W, VIEW_H, ROWS = 844, 390, 6.75
BG = (20, 18, 29, 255)

def font(n):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()

class Pack:
    """sprites from one or more static.json folders; the first source that has an id wins (like approved.json + except)"""
    def __init__(self, *folders):
        self.s = {}
        for f in folders:
            meta = json.load(open(os.path.join(f, "static.json")))["sprites"]
            for k, e in meta.items():
                if k not in self.s: self.s[k] = (f, e)
        self.cache = {}
    def has(self, k): return k in self.s
    def frames(self, k):
        return self.s[k][1].get("frames", 1)
    def layer_imgs(self, k, frame=0):
        f, e = self.s[k]; out = []
        fw = e.get("frameWidth", e["size"][0])
        for ln in e["layers"]:
            key = (k, ln, frame)
            if key not in self.cache:
                im = Image.open(os.path.join(f, e["files"][ln])).convert("RGBA")
                n = max(1, im.width // fw); fr = min(frame, n - 1)
                self.cache[key] = im.crop((fr * fw, 0, (fr + 1) * fw, im.height))
            out.append(self.cache[key])
        return out, e
    def draw(self, cv, k, x, y, frame=0, alpha=1.0, only=None):
        if not self.has(k): return
        ims, e = self.layer_imgs(k, frame)
        ax, ay = e["anchorPx"]
        for ln, im in zip(e["layers"], ims):
            if only and ln not in only: continue
            if alpha < 1:
                im = im.copy(); im.putalpha(im.getchannel("A").point(lambda a: int(a * alpha)))
            cv.alpha_composite(im, (round(x - ax), round(y - ay)))

def h32(col, row):
    return ((col * 73856093) & 0xffffffff) ^ ((row * 19349663) & 0xffffffff)
def depth_at(y): return 3 + y / 10000

# ------------------------------------------------------------------ the hero (hero v2 rig, idle, white gi and belt)
HJ = os.path.join(ART, "claude-hero-v2", "sprites", "body-a")
hj = json.load(open(os.path.join(HJ, "player-a.json")))
def tint(im, rgb):
    r, g, b = [Image.new("L", im.size, c) for c in rgb]
    t = ImageChops.multiply(im.convert("RGB"), Image.merge("RGB", (r, g, b))).convert("RGBA"); t.putalpha(im.getchannel("A")); return t
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def hero_img(anim="idle", d="S", f=0):
    a = hj["animations"][anim]; row = hj["directions"].index(d); fw, fh = hj["frameWidth"], hj["frameHeight"]
    cv = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    for ln, tn in (("body", None), ("skin", "#efc3a4"), ("gi", "#f2f2f2"), ("belt", "#f4f1ea"), ("belt-rim", None), ("face-01", None), ("hair-02", "#3a2519")):
        if ln not in a["sheets"]: continue
        im = Image.open(os.path.join(HJ, a["sheets"][ln])).convert("RGBA").crop((f * fw, row * fh, (f + 1) * fw, (row + 1) * fh))
        if tn: im = tint(im, hexrgb(tn))
        cv.alpha_composite(im)
    s = T / hj["pixelsPerTile"]
    return cv.resize((round(fw * s), round(fh * s)), Image.LANCZOS), (hj["anchor"]["x"] * s, hj["anchor"]["y"] * s)
HERO = hero_img()
def draw_hero(cv, x, y):
    im, (ax, ay) = HERO
    sh = Image.new("RGBA", cv.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([x - 22, y - 8, x + 22, y + 8], fill=(10, 10, 20, 70))
    cv.alpha_composite(sh); cv.alpha_composite(im, (round(x - ax), round(y - ay)))
def red_circle(cv, x, y, r, fill):
    lay = Image.new("RGBA", cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 59, 48, 41), outline=(255, 59, 48, 230), width=4)
    d.ellipse([x - r * fill, y - r * fill, x + r * fill, y + r * fill], fill=(255, 59, 48, 102))
    cv.alpha_composite(lay)

# ------------------------------------------------------------------ variant picking (the small code change the README proposes)
def variant(pack, k, h):
    n = 1
    while pack.has(f"{k}-{n + 1}"): n += 1
    i = (h >> 7) % n
    return k if i == 0 else f"{k}-{i + 1}"

# ------------------------------------------------------------------ rooms
def load_room(rid):
    return json.load(open(os.path.join(REPO, "content", "rooms", rid + ".json")))["tiles"]

def tutorial_room(pack, old_pack, variants=False, circles=()):
    tiles = load_room("tutorial-path"); H, W = len(tiles), len(tiles[0])
    wall = lambda r, c: tiles[r][c] in "#D"
    cv = Image.new("RGBA", (W * T, H * T), BG)
    items = []
    seq = [0]
    def add(depth, fn): seq[0] += 1; items.append((depth, seq[0], fn))
    mid = W // 2
    for row in range(H):
        for col in range(W):
            x, y = col * T, row * T; h = h32(col, row)
            if wall(row, col):
                k = "hedge-face" if row == 0 else "hedge-block"
                if variants: k = variant(pack, k, h)
                add(0.5 if row == 0 else depth_at(y + 1), lambda k=k, x=x, y=y: pack.draw(cv, k, x, y + T))
                continue
            k = "path" if col == mid else "path-edge-w" if col == mid - 1 else "path-edge-e" if col == mid + 1 else ("grass-flowers" if h % 100 < 15 else "grass")
            if variants and k != "grass-flowers": k = variant(pack, k, h)
            add(0, lambda k=k, x=x, y=y: pack.draw(cv, k, x, y))
    add(0.55, lambda: old_pack.draw(cv, "tower-foot", (mid + 0.5) * T, 2 * T))
    for col, row in ((0, 4), (W - 1, 6), (0, 8), (W - 1, 10)):
        add(depth_at((row + 1) * T), lambda col=col, row=row: old_pack.draw(cv, "decor-tree", (col + 0.5) * T, (row + 1) * T))
    hx, hy = 6.5 * T, 10.55 * T
    add(0.45, lambda: [red_circle(cv, (6.5 + dx) * T, (10.55 + dy) * T, 0.62 * T, f) for dx, dy, f in circles])
    add(depth_at(hy), lambda: draw_hero(cv, hx, hy))
    for _, _, fn in sorted(items, key=lambda t: (t[0], t[1])): fn()
    return cv, (hx, hy)

def t1_room(pack, old_pack, rid, variants=False, props=False, circles=(), hero_at=None, open_door=None):
    tiles = load_room(rid); H, W = len(tiles), len(tiles[0])
    walls = [[ch in "#D" for ch in r] for r in tiles]
    wall = lambda r, c: r < 0 or c < 0 or r >= H or c >= W or walls[r][c]
    cv = Image.new("RGBA", (W * T, H * T), BG)
    items = []; seq = [0]
    def add(depth, fn): seq[0] += 1; items.append((depth, seq[0], fn))
    for row in range(H):
        for col in range(W):
            x, y = col * T, row * T
            inside = 0 < row < H - 1 and 0 < col < W - 1
            pillar = walls[row][col] and inside and not wall(row - 1, col) and not wall(row + 1, col) and not wall(row, col - 1) and not wall(row, col + 1)
            h = h32(col, row)
            if not walls[row][col] or pillar:
                p = h % 100
                k = "floor-worn" if p < 8 else "floor-quad" if p < 30 else "floor-big"
                if variants: k = variant(pack, k, h)
                add(0, lambda k=k, x=x, y=y: pack.draw(cv, k, x, y))
                if props and not walls[row][col] and row > 1 and (h >> 11) % 100 < 3 and pack.has("crack-a"):
                    ck = "crack-a" if (h >> 3) % 2 else "crack-b"
                    add(0.01, lambda ck=ck, x=x, y=y: pack.draw(cv, ck, x + T / 2, y + T / 2))
            if not walls[row][col]: continue
            if row == 0:
                k = variant(pack, "wall-face", h) if variants else "wall-face"
                add(0.5, lambda k=k, x=x, y=y: pack.draw(cv, k, x, y))
            elif pillar:
                add(depth_at(y + T / 2), lambda x=x, y=y: pack.draw(cv, "pillar", x + T / 2, y + T))
            else:
                k = variant(pack, "wall-block", h) if variants else "wall-block"
                add(depth_at(y + 1), lambda k=k, x=x, y=y: pack.draw(cv, k, x, y))
    doors = [c for c, ch in enumerate(tiles[0]) if ch == "D"]
    for i, c in enumerate(doors):
        kind = ["battle", "treasure", "rest"][i % 3]
        fr = 1 if open_door == i else 0
        if props and pack.has("door-light"):
            add(0.45, lambda c=c, fr=fr: pack.draw(cv, "door-light", (c + 0.5) * T, T, alpha=1.0 if fr else 0.55))
        add(0.6, lambda c=c, kind=kind, fr=fr: old_pack.draw(cv, "door-" + kind, (c + 0.5) * T, T, frame=fr))
    if props:
        for c in range(1, W - 1):
            if tiles[0][c] != "#": continue
            near = [abs(c - d) for d in doors]
            if min(near) == 2 and pack.has("torch"):
                add(0.58, lambda c=c: pack.draw(cv, "torch", (c + 0.5) * T, T, frame=(c * 3) % pack.frames("torch")))
            gaps = sorted(doors)
            for a, b in zip(gaps, gaps[1:]):
                if (b - a) >= 5 and c == (a + b) // 2 and pack.has("banner"):
                    add(0.58, lambda c=c: pack.draw(cv, "banner", (c + 0.5) * T, T, frame=(c * 5) % pack.frames("banner")))
    hx, hy = hero_at or ((W / 2) * T, (H - 2.5) * T)
    add(0.45, lambda: [red_circle(cv, cx * T, cy * T, r * T, f) for cx, cy, r, f in circles])
    add(depth_at(hy), lambda: draw_hero(cv, hx, hy))
    for _, _, fn in sorted(items, key=lambda t: (t[0], t[1])): fn()
    return cv, (hx, hy)

def game_view(room, focus, top_strip=1.1):
    """the phone camera: 6.75 rows high, follows the hero, kept inside the room (plus the strip above the top wall)"""
    z = VIEW_H / (ROWS * T)
    vw, vh = VIEW_W / z, VIEW_H / z
    W, H = room.size
    fx, fy = focus
    x0 = (W - vw) / 2 if vw >= W else min(max(fx - vw / 2, 0), W - vw)
    y0 = min(max(fy - vh / 2, -top_strip * T), H - vh + 0.35 * T)
    big = Image.new("RGBA", (int(math.ceil(vw)) + 2, int(math.ceil(vh)) + 2), BG)
    big.alpha_composite(room, (round(-x0), round(-y0)))
    return big.resize((VIEW_W, VIEW_H), Image.LANCZOS)

def label(im, text, sub=None):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 30], fill=(20, 18, 29, 215))
    d.text((10, 4), text, font=font(18), fill=(255, 255, 255))
    if sub: d.text((im.width - 10, 7), sub, font=font(13), fill=(200, 200, 215), anchor="ra")
    return im
def stack(*ims, gap=8):
    W = max(i.width for i in ims); H = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGBA", (W, H), (40, 38, 52, 255)); y = 0
    for i in ims: out.alpha_composite(i, (0, y)); y += i.height + gap
    return out

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    OLD_TUT = Pack(os.path.join(ART, "tutorial-path", "sprites"))
    NEW_TUT = Pack(os.path.join(V2, "sprites", "tutorial"), os.path.join(ART, "tutorial-path", "sprites"))
    circ = [(2, 0.4, 0.75), (-2, -1.2, 0.35)]
    shot = Image.open(SHOT).convert("RGBA").resize((VIEW_W, VIEW_H), Image.LANCZOS)
    b, f = tutorial_room(OLD_TUT, OLD_TUT, circles=circ)
    before = game_view(b, f)
    a1, f = tutorial_room(NEW_TUT, OLD_TUT, circles=circ)
    after1 = game_view(a1, f)
    a2, f = tutorial_room(NEW_TUT, OLD_TUT, variants=True, circles=circ)
    after2 = game_view(a2, f)
    for im, n in ((before, "tutorial-before-mock.png"), (after1, "tutorial-after-same-code.png"), (after2, "tutorial-after-with-variants.png")):
        im.save(os.path.join(OUT, n))
    stack(label(shot.copy(), "BEFORE: in the game today (Jay's screenshot)"),
          label(before.copy(), "BEFORE: same room rebuilt from today's tiles", "with two warning circles for the readability check"),
          label(after1.copy(), "AFTER v2, no code change (same ids, the game's own tile picks)"),
          label(after2.copy(), "AFTER v2 + extra variants (3-line code change in GameScene)")).convert("RGB").save(os.path.join(OUT, "tutorial-before-after.png"))
    a2.convert("RGB").save(os.path.join(OUT, "tutorial-full-room-v2.png"))

    t1_new = os.path.join(V2, "sprites", "t1")
    if os.path.exists(os.path.join(t1_new, "static.json")):
        OLD_T1 = Pack(os.path.join(ART, "tower-rooms", "sprites"))
        NEW_T1 = Pack(t1_new, os.path.join(ART, "tower-rooms", "sprites"))
        rid = "w-lantern-room"; hero = (10.5 * T, 8.6 * T)
        circ1 = [(7.2, 7.4, 0.9, 0.6), (13.0, 6.0, 0.7, 0.3)]
        b, f = t1_room(OLD_T1, OLD_T1, rid, circles=circ1, hero_at=hero)
        a1, _ = t1_room(NEW_T1, OLD_T1, rid, circles=circ1, hero_at=hero)
        a2, _ = t1_room(NEW_T1, OLD_T1, rid, variants=True, props=True, circles=circ1, hero_at=hero)
        hero_top = (10.5 * T, 1.9 * T)
        b_top, _ = t1_room(OLD_T1, OLD_T1, rid, hero_at=hero_top)
        a_top, _ = t1_room(NEW_T1, OLD_T1, rid, variants=True, props=True, hero_at=hero_top, open_door=1)
        for im, n in ((game_view(b, f), "t1-before-mock.png"), (game_view(a1, f), "t1-after-same-code.png"), (game_view(a2, f), "t1-after-with-variants-and-props.png")):
            im.save(os.path.join(OUT, n))
        stack(label(game_view(b, f), "BEFORE: White-belt room (Lantern Room) from today's tiles", "two warning circles"),
              label(game_view(a1, f), "AFTER v2, no code change"),
              label(game_view(a2, f), "AFTER v2 + variants + dressing props (needs the code change)")).convert("RGB").save(os.path.join(OUT, "t1-before-after.png"))
        stack(label(game_view(b_top, hero_top), "BEFORE: the door wall"),
              label(game_view(a_top, hero_top), "AFTER: v2 walls, torches, banner, lit doorway (middle door open)")).convert("RGB").save(os.path.join(OUT, "t1-door-wall-before-after.png"))
        rid2 = "w-pillar-court"; hero2 = (10.5 * T, 9.5 * T)
        b, f = t1_room(OLD_T1, OLD_T1, rid2, hero_at=hero2, circles=[(7.5, 7.5, 0.8, 0.5)])
        a, _ = t1_room(NEW_T1, OLD_T1, rid2, variants=True, props=True, hero_at=hero2, circles=[(7.5, 7.5, 0.8, 0.5)])
        stack(label(game_view(b, f), "BEFORE: Pillar Court"), label(game_view(a, f), "AFTER: Pillar Court v2")).convert("RGB").save(os.path.join(OUT, "t1-pillar-court-before-after.png"))
    print("previews written to", OUT)
