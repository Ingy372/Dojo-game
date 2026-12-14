"""Sharpness sample: the same scene twice at a real phone's pixels (2532 x 1170, 3 pixels per point).
"today" = each piece shrunk to the size the game stores now, then stretched by the phone (smooth stretch, like the GPU).
"sharp" = each piece stored at 160 px per tile. Usage: python compose.py <scratch> <repo> <outdir>"""
import sys, os, json, random
from PIL import Image

S, REPO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 2532, 1170
TILE = H / 6.75            # screen pixels per tile on the phone
SRC = 160                  # px per tile of the sharp renders


def place(canvas, im, x, y, today_ppt, mode):
    """Paste a 160-ppt piece with its top-left at screen (x, y)."""
    w, h = max(1, round(im.width * TILE / SRC)), max(1, round(im.height * TILE / SRC))
    if mode == 'today':
        k = today_ppt / SRC
        small = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        out = small.resize((w, h), Image.BILINEAR)
    else:
        out = im.resize((w, h), Image.LANCZOS)
    canvas.alpha_composite(out, (round(x), round(y)))


def premul_safe(im):
    return im.convert('RGBA')


def tint(im, hexcol):
    r, g, b = int(hexcol[1:3], 16), int(hexcol[3:5], 16), int(hexcol[5:7], 16)
    px = im.split()
    return Image.merge('RGBA', (px[0].point(lambda v: v * r // 255), px[1].point(lambda v: v * g // 255), px[2].point(lambda v: v * b // 255), px[3]))


def frame(path, fw, fh, row, col=0):
    im = premul_safe(Image.open(path))
    return im.crop((col * fw, row * fh, (col + 1) * fw, (row + 1) * fh))


def hero():
    d = os.path.join(S, 'hero160')
    tints = {'body': None, 'skin': '#f0b98d', 'gi': '#ffffff', 'belt': '#ffffff', 'face-01': None, 'hair-01': '#4a2c1d'}
    out = Image.new('RGBA', (256, 320), (0, 0, 0, 0))
    for layer, t in tints.items():
        p = os.path.join(d, f'player-a_{layer}_idle.png')
        if not os.path.exists(p):
            print('no hero layer', layer); continue
        f = frame(p, 256, 320, 0)
        out.alpha_composite(tint(f, t) if t else f)
    return out


def brute():
    d = os.path.join(REPO, 'incoming-art/claude-enemies-t1/brute/sprites')
    out = Image.new('RGBA', (416, 416), (0, 0, 0, 0))
    for layer in ('body', 'glow', 'light'):
        out.alpha_composite(frame(os.path.join(d, f'brute_{layer}_idle.png'), 416, 416, 4))
    return out


def shadow(canvas, cx, cy, rw, rh):
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(sh).ellipse((cx - rw, cy - rh, cx + rw, cy + rh), fill=(20, 18, 28, 70))
    canvas.alpha_composite(sh)


def tower(mode):
    d = os.path.join(S, 'tower160')
    c = Image.new('RGBA', (W, H), (47, 42, 61, 255))
    tiles = [premul_safe(Image.open(os.path.join(d, f'floor-{n}_floor-{n}.png'))) for n in ('big', 'quad', 'worn')]
    wall = premul_safe(Image.open(os.path.join(d, 'wall-face_wall-face.png')))
    random.seed(4)
    cols = int(W / TILE) + 2
    TOP = 48   # the wall's cap shows above its tile
    bg = Image.new('RGBA', (cols * SRC, 8 * SRC + TOP), (47, 42, 61, 255))
    for r in range(1, 8):
        for col in range(cols):
            t = tiles[0] if random.random() < 0.6 else tiles[random.randint(1, 2)]
            bg.alpha_composite(t, (col * SRC, r * SRC + TOP))
    for col in range(cols):
        bg.alpha_composite(wall, (col * SRC, 0))
    for name, tx in (('door-battle', 5), ('door-treasure', 9)):
        im = premul_safe(Image.open(os.path.join(d, f'{name}_{name}.png'))); im = im.crop((0, 0, im.width // 2, im.height))
        bg.alpha_composite(im, (tx * SRC + SRC // 2 - im.width // 2, SRC + TOP - im.height))
    place(c, bg, -TILE * 0.3, -TILE * 0.35, 48, mode)
    k = TILE / SRC
    hx, hy = W * 0.42, H * 0.62
    shadow(c, hx, hy, TILE * 0.36, TILE * 0.14)
    place(c, hero(), hx - 128 * k, hy - 320 * 0.856 * k, 72, mode)
    bx, by = W * 0.60, H * 0.50
    shadow(c, bx, by, TILE * 0.6, TILE * 0.22)
    b = brute(); b = b.resize((round(b.width * 1.25), round(b.height * 1.25)), Image.LANCZOS)   # the game draws them 25% bigger
    place(c, b, bx - 208 * 1.25 * k, by - 341 * 1.25 * k, 96 / 1.25, mode)
    return c


def town(mode, full, hx_tile, hy_tile):
    """full = the whole town composite at 160 ppt; the view is centred on the hero's tile (rows counted in the picture)."""
    vw, vh = W / TILE * SRC, H / TILE * SRC
    x0 = max(0, min(full.width - vw, hx_tile * SRC - vw / 2)); y0 = max(0, min(full.height - vh, hy_tile * SRC - vh * 0.55))
    crop = full.crop((round(x0), round(y0), round(x0 + vw), round(y0 + vh)))
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    place(c, crop, 0, 0, 48, mode)
    k = TILE / SRC
    hx, hy = (hx_tile * SRC - x0) * k, (hy_tile * SRC - y0) * k
    shadow(c, hx, hy, TILE * 0.36, TILE * 0.14)
    place(c, hero(), hx - 128 * k, hy - 320 * 0.856 * k, 72, mode)
    return c


def save(name, today, sharp):
    today.convert('RGB').save(os.path.join(OUT, f'{name}-today.jpg'), quality=93)
    sharp.convert('RGB').save(os.path.join(OUT, f'{name}-sharp.jpg'), quality=93)
    # One picture, split down the middle: left half today, right half sharp.
    split = today.copy(); split.paste(sharp.crop((W // 2, 0, W, H)), (W // 2, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(split).line((W // 2, 0, W // 2, H), fill=(255, 255, 255, 255), width=4)
    split.convert('RGB').save(os.path.join(OUT, f'{name}-split.jpg'), quality=93)
    # A close-up of the middle (what the eye notices): today above, sharp below.
    box = (W // 2 - 520, H // 2 - 200, W // 2 + 520, H // 2 + 260)
    zoom = Image.new('RGB', (1040, 920 + 8), (255, 255, 255))
    zoom.paste(today.crop(box).convert('RGB'), (0, 0)); zoom.paste(sharp.crop(box).convert('RGB'), (0, 468))
    zoom.save(os.path.join(OUT, f'{name}-closeup.jpg'), quality=93)


if __name__ == '__main__':
    save('tower', tower('today'), tower('sharp'))
    tf = os.path.join(S, 'townprev', 'town-stage-1-full.png')
    if os.path.exists(tf):
        full = premul_safe(Image.open(tf))
        hx, hy = float(sys.argv[4]) if len(sys.argv) > 4 else 23, float(sys.argv[5]) if len(sys.argv) > 5 else 20
        save('town', town('today', full, hx, hy), town('sharp', full, hx, hy))
    print('done')
