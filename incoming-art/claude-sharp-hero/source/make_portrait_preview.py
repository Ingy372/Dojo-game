"""Portrait previews: contact sheet, animated GIFs (idle and talk) and old-vs-new at the same on-screen size.
Run from the repository root: python incoming-art/claude-sharp-hero/source/make_portrait_preview.py"""
import json
from PIL import Image, ImageDraw
O = 'incoming-art/claude-sharp-hero'
BG = (58, 52, 70, 255)
meta = json.load(open(f'{O}/portrait-jay/sensei-jay.json'))
FW = meta['frameWidth']
def frames(anim):
    a = meta['animations'][anim]; s = Image.open(f"{O}/portrait-jay/{a['sheets']['staff']}").convert('RGBA')
    return [s.crop((i * FW, 0, (i + 1) * FW, FW)) for i in range(a['frames'])], a['fps']
idle, ifps = frames('npc_idle'); talk, tfps = frames('portrait_talk')
def on_bg(f, glow=True):
    b = Image.new('RGBA', f.size, BG)
    if glow:
        d = ImageDraw.Draw(b); r = f.width * 0.42
        d.ellipse((f.width / 2 - r, f.height * 0.40 - r, f.width / 2 + r, f.height * 0.40 + r), fill=(140, 120, 80, 255))
    b.alpha_composite(f); return b
# contact sheet: idle row (12), talk rows (24 in 2 rows of 12), at half size
cs = Image.new('RGBA', (12 * FW // 2, 3 * FW // 2), BG)
for i, f in enumerate(idle + talk):
    cs.alpha_composite(on_bg(f).resize((FW // 2, FW // 2), Image.LANCZOS), ((i % 12) * FW // 2, (i // 12) * FW // 2))
cs.save(f'{O}/preview/portrait-sheet.png')
for name, fr, fps in (('idle', idle, ifps), ('talk', talk, tfps)):
    g = [on_bg(f).convert('RGB') for f in fr]
    g[0].save(f'{O}/preview/portrait-{name}.gif', save_all=True, append_images=g[1:], duration=int(1000 / fps), loop=0)
# old vs new at the same on-screen size: the game's staff-jay sprite (128 x 192, 80 px per tile) scaled up to the
# portrait's 404 px per tile with nearest neighbour (what a phone at ~3x shows of the old 1.45x sprite), cropped alike
old_meta = json.load(open('incoming-art/claude-staff/sprites/jay/staff-jay.json'))
ow, oh = old_meta['frameWidth'], old_meta['frameHeight']
osheet = Image.open('incoming-art/claude-staff/sprites/jay/' + old_meta['animations']['npc_idle']['sheets']['staff']).convert('RGBA')
dirs = old_meta['directions']; row = dirs.index('S')
of = osheet.crop((0, row * oh, ow, (row + 1) * oh))
k = meta['pixelsPerTile'] / old_meta['pixelsPerTile']
big = of.resize((round(ow * k), round(oh * k)), Image.NEAREST)
# line the two up on the feet point (both renders use the same camera; the anchor is the feet)
ax, ay = old_meta['anchor']['x'] * k, old_meta['anchor']['y'] * k
nx, ny = meta['anchor']['x'], meta['anchor']['y']
crop = big.crop((round(ax - nx), round(ay - ny), round(ax - nx) + FW, round(ay - ny) + FW))
cmp = Image.new('RGBA', (FW * 2 + 24, FW + 40), BG)
cmp.alpha_composite(on_bg(crop), (0, 40)); cmp.alpha_composite(on_bg(idle[0]), (FW + 24, 40))
d = ImageDraw.Draw(cmp)
d.text((8, 12), f'OLD: game sprite blown up {k:.2f}x', fill=(255, 255, 255, 255))
d.text((FW + 32, 12), 'NEW: portrait render 384 x 384', fill=(255, 255, 255, 255))
cmp.save(f'{O}/preview/portrait-old-vs-new.png')
print('ok', k)
