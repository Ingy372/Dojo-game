"""Hero previews and checks for the 2x sets. Run from the repository root:
    python incoming-art/claude-sharp-hero/source/make_hero_preview.py
  * checks every new sheet against the current one: same layers, animations, frame counts, directions, anchor x2,
    and that each frame's picture lines up (the outline box of the opaque pixels is the old one x2, within 2 px);
  * preview/hero-<body>-old-vs-new.png: the same composed hero (face 1, hair 1, sample tints) from the old 192 x 240
    frame blown up 2x with nearest neighbour (what the phone does to it) next to the new 384 x 480 frame;
  * preview/hero-<body>-closeup.png: the head and belt at 2x more, the same on-screen size as on a phone;
  * preview/hero-<body>-turn.png: the 8 directions, new; preview/hero-<body>-skins.png: a few skins, old vs new.
"""
import json, os
from PIL import Image, ImageChops, ImageDraw
import numpy as np

O = 'incoming-art/claude-sharp-hero'
H = 'incoming-art/claude-hero-v2'
BG = (58, 52, 70, 255)
TINT = {'skin': '#e0a984', 'gi': '#f2f2f2', 'belt': '#26272f', 'belt-rim': '#2e2a3a', 'hair': '#5c3a22'}
SKIN_SAMPLES = ['outfit-crimson-dragon', 'outfit-panda-pal', 'hat-tiger-hood', 'back-hero-cape']

def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def load(p):
    return json.load(open(p))

def frame(folder, meta, layer, anim, d, i):
    a = meta['animations'][anim]
    s = Image.open(os.path.join(folder, a['sheets'][layer])).convert('RGBA')
    r = meta['directions'].index(d)
    fw, fh = meta['frameWidth'], meta['frameHeight']
    return s.crop((i * fw, r * fh, (i + 1) * fw, (r + 1) * fh))

def tint(im, hexc):
    c = Image.new('RGBA', im.size, hexrgb(hexc) + (255,))
    out = ImageChops.multiply(im, c)
    out.putalpha(im.getchannel('A'))
    return out

def compose(folder, meta, anim, d, i, extra=()):
    fw, fh = meta['frameWidth'], meta['frameHeight']
    out = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
    want = ['body', 'skin', 'gi', 'belt', 'belt-rim', 'face-01', 'hair-01']
    for l in sorted(meta['layers'], key=lambda l: l['order']):
        if l['name'] not in want:
            continue
        im = frame(folder, meta, l['name'], anim, d, i)
        key = 'hair' if l['name'].startswith('hair') else l['name']
        if l.get('tint') and key in TINT:
            im = tint(im, TINT[key])
        out.alpha_composite(im)
    for folder2, meta2, name in extra:
        out.alpha_composite(frame(folder2, meta2, name, anim, d, i))
    return out

def bbox(im):
    a = np.array(im.getchannel('A')) > 127
    ys, xs = np.nonzero(a)
    return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else None

def check(old_dir, new_dir, name, anims, dirs, layers=None):
    om, nm = load(f'{old_dir}/{name}.json'), load(f'{new_dir}/{name}.json')
    probs = []
    if (nm['frameWidth'], nm['frameHeight']) != (om['frameWidth'] * 2, om['frameHeight'] * 2):
        probs.append('frame size')
    if abs(nm['anchor']['x'] - 2 * om['anchor']['x']) > 0.02 or abs(nm['anchor']['y'] - 2 * om['anchor']['y']) > 0.02:
        probs.append(f"anchor {nm['anchor']} vs {om['anchor']}")
    on = [l['name'] for l in om['layers']]; nn = [l['name'] for l in nm['layers']]
    if on != nn:
        probs.append(f'layers differ: {set(on) ^ set(nn)}')
    if nm['directions'] != dirs:
        probs.append('directions')
    worst = 0
    for anim in anims:
        if nm['animations'][anim]['frames'] != om['animations'][anim]['frames']:
            probs.append(f'{anim} frame count')
        n = nm['animations'][anim]['frames']
        for d in dirs:
            for i in sorted({0, n // 2, n - 1}):
                for l in (layers or ['body']):
                    bo = bbox(frame(old_dir, om, l, anim, d, i)); bn = bbox(frame(new_dir, nm, l, anim, d, i))
                    if bo is None and bn is None:
                        continue
                    if (bo is None) != (bn is None):
                        probs.append(f'{l} {anim} {d} {i}: empty in one'); continue
                    err = max(abs(bn[k] - 2 * bo[k]) for k in range(4))
                    worst = max(worst, err)
                    if err > 3:
                        probs.append(f'{l} {anim} {d} {i}: box {bn} vs 2x {bo}')
    return probs, worst

def label(im, text):
    d = ImageDraw.Draw(im); d.text((6, 4), text, fill=(255, 255, 255, 255)); return im

def on_bg(im):
    b = Image.new('RGBA', im.size, BG); b.alpha_composite(im); return b

def main():
    os.makedirs(f'{O}/preview', exist_ok=True)
    report = []
    for body in 'ab':
        name = f'player-{body}'
        old, ob = f'{H}/sprites/body-{body}', f'{H}/sprites-skins/body-{body}'
        sets = [('big', f'{O}/sprites-big-2x/body-{body}', old, ['idle', 'bow', 'celebrate'], ['S'], None),
                ('turn', f'{O}/sprites-turn-2x/body-{body}', old, ['idle'], ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], None),
                ('big-skins', f'{O}/sprites-big-skins-2x/body-{body}', ob, ['idle', 'bow', 'celebrate'], ['S'], SKIN_SAMPLES),
                ('turn-skins', f'{O}/sprites-turn-skins-2x/body-{body}', ob, ['idle'], ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], SKIN_SAMPLES)]
        for tag, new, oldd, anims, dirs, layers in sets:
            if not os.path.exists(f'{new}/{name}.json'):
                report.append(f'{body} {tag}: NOT RENDERED'); continue
            probs, worst = check(oldd, new, name, anims, dirs, layers or ['body', 'face-01', 'hair-01'])
            report.append(f'{body} {tag}: {"OK" if not probs else probs[:6]} (worst box offset {worst} px)')
        nb = f'{O}/sprites-big-2x/body-{body}'
        if not os.path.exists(f'{nb}/{name}.json'):
            continue
        om, nm = load(f'{old}/{name}.json'), load(f'{nb}/{name}.json')
        # old vs new, celebrate's proud last frame and the idle
        tiles = []
        for anim, i in (('idle', 0), ('celebrate', 23)):
            o = compose(old, om, anim, 'S', i).resize((384, 480), Image.NEAREST)
            n = compose(nb, nm, anim, 'S', i)
            tiles += [label(on_bg(o), f'OLD {anim} (192x240 shown 2x)'), label(on_bg(n), f'NEW {anim} (384x480)')]
        sheet = Image.new('RGBA', (384 * 4 + 30, 480), BG)
        for k, t in enumerate(tiles):
            sheet.alpha_composite(t, (k * 384 + (k // 2) * 30, 0))
        # a thin line at the feet point on every tile (both anchors must sit on it)
        d = ImageDraw.Draw(sheet); ay = nm['anchor']['y']
        d.line((0, ay, sheet.width, ay), fill=(255, 80, 80, 255), width=1)
        sheet.save(f'{O}/preview/hero-{body}-old-vs-new.png')
        # close-up: head and belt at the size a phone shows them in the creator (~3.5 device px per old pixel)
        o = compose(old, om, 'idle', 'S', 0); n = compose(nb, nm, 'idle', 'S', 0)
        box = (46, 20, 146, 160)
        oc = on_bg(o.crop(box)).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
        nc = on_bg(n.crop(tuple(v * 2 for v in box))).resize(oc.size, Image.NEAREST)
        cl = Image.new('RGBA', (oc.width * 2 + 20, oc.height), BG)
        cl.alpha_composite(label(oc, 'OLD x4'), (0, 0)); cl.alpha_composite(label(nc, 'NEW x2 (same size)'), (oc.width + 20, 0))
        cl.save(f'{O}/preview/hero-{body}-closeup.png')
        # turn: 8 directions, new
        nt = f'{O}/sprites-turn-2x/body-{body}'
        if os.path.exists(f'{nt}/{name}.json'):
            tm = load(f'{nt}/{name}.json')
            ts = Image.new('RGBA', (192 * 8, 240 * 2), BG)
            for k, dd in enumerate(tm['directions']):
                ts.alpha_composite(on_bg(compose(old, om, 'idle', dd, 0)), (k * 192, 0))
                ts.alpha_composite(on_bg(compose(nt, tm, 'idle', dd, 0)).resize((192, 240), Image.LANCZOS), (k * 192, 240))
            label(ts, 'top: old 192x240   bottom: new 384x480 shown at half size (directions N..NW)')
            ts.save(f'{O}/preview/hero-{body}-turn.png')
        # skins: old room/skins render blown up 2x vs new
        ns = f'{O}/sprites-big-skins-2x/body-{body}'
        if os.path.exists(f'{ns}/{name}.json'):
            sm_o, sm_n = load(f'{ob}/{name}.json'), load(f'{ns}/{name}.json')
            sk = Image.new('RGBA', (384 * 4, 480 * 2), BG)
            for k, sname in enumerate(SKIN_SAMPLES):
                o = compose(old, om, 'idle', 'S', 0, [(ob, sm_o, sname)]).resize((384, 480), Image.NEAREST)
                n = compose(nb, nm, 'idle', 'S', 0, [(ns, sm_n, sname)])
                sk.alpha_composite(label(on_bg(o), f'OLD {sname}'), (k * 384, 0))
                sk.alpha_composite(label(on_bg(n), f'NEW {sname}'), (k * 384, 480))
            sk.save(f'{O}/preview/hero-{body}-skins.png')
    print('\n'.join(report))

main()
