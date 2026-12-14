#!/usr/bin/env python3
"""Art import step: approved renders in incoming-art/ -> packed art the game loads.

Run from the repository root:

    python3 tools/art-import/import_art.py

What it does (the same way every time):
  1. Reads the list of approved art in tools/art-import/approved.json.
  2. Cuts every sprite sheet into frames, shrinks them to the game's tile size
     (80 px per tile in the renders -> 48 px per tile in the game), trims the empty
     border, and drops empty and repeated frames.
  3. Packs the frames into a few 2048 x 2048 lossless WebP pages per pack and writes
     assets/art/<pack>.json describing where every frame is, plus the animation
     data the game needs (frame rates, loops, feet points, key frames, tints).

It never changes anything in incoming-art/. Needs Python 3 and Pillow.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CONFIG = os.path.join(os.path.dirname(__file__), 'approved.json')
PAGE = 2048  # largest page size every phone can load safely
PAD = 2  # transparent gap between frames so neighbours never bleed in
# R-STANCE-a: renders tag a stance idle with `form` and the old ids; the game reads `stance`.
# approved.json's "stanceIds" maps the delivered ids to the game's ids (filled in by main()).
STANCE_IDS: dict[str, str] = {}


def rel(*p: str) -> str:
    return os.path.join(ROOT, *p)


def shrink(im: Image.Image, scale: float) -> Image.Image:
    if scale == 1:
        return im
    w, h = max(1, round(im.width * scale)), max(1, round(im.height * scale))
    # Resize with premultiplied alpha so soft edges don't get dark fringes.
    return im.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA')


class Packer:
    """Collects unique trimmed frames and packs them into pages (simple shelf packing)."""

    def __init__(self) -> None:
        self.images: list[Image.Image] = []
        self.frames: list[list[int]] = []  # [page, x, y, w, h, offX, offY, srcW, srcH]
        self.by_hash: dict[str, int] = {}
        # Sharp packs (Dec 3): store pictures up to `mul` times larger than the pack's normal size.
        self.mul = 1.0
        # "extrude" packs (tower floors v2, Dec 13): each frame's edge pixels are copied one pixel out into the gap,
        # so seamless ground tiles drawn side by side never show a thin see-through line where the phone's
        # smoothing reads past the frame's edge.
        self.extrude = False

    def add_scaled(self, im: Image.Image, scale: float) -> int:
        """Adds a source picture that the pack normally stores at `scale`. A sharp pack stores it up to `mul`
        times larger (never larger than the source) and notes the frame's own "res": picture pixels per pack pixel.
        The game draws such a frame at 1/res, so sizes, anchors and trims stay in the pack's normal pixels."""
        pic = min(1.0, scale * self.mul)
        res = pic / scale
        if res <= 1.001:
            return self.add(shrink(im, scale))
        return self.add(shrink(im, pic), res=res)

    def add(self, im: Image.Image, trim: bool = True, res: float = 1.0) -> int:
        """Returns the frame id, or -1 for an empty frame. trim=False keeps the full canvas (9-slice art)."""
        bbox = im.getchannel('A').point(lambda a: 255 if a > 2 else 0).getbbox()
        if not bbox:
            return -1
        if not trim:
            bbox = (0, 0, im.width, im.height)
        crop = im.crop(bbox)
        key = hashlib.md5(crop.tobytes() + bytes(f'{bbox}{im.size}', 'ascii')).hexdigest()
        if key in self.by_hash:
            return self.by_hash[key]
        fid = len(self.frames)
        self.by_hash[key] = fid
        self.images.append(crop)
        if res != 1.0:
            # w and h stay in picture pixels (where the frame is on the page); the trim and full size are in pack pixels.
            self.frames.append([0, 0, 0, crop.width, crop.height, round(bbox[0] / res, 3), round(bbox[1] / res, 3),
                                round(im.width / res, 3), round(im.height / res, 3), round(res, 4)])
        else:
            self.frames.append([0, 0, 0, crop.width, crop.height, bbox[0], bbox[1], im.width, im.height])
        return fid

    def pack(self) -> list[Image.Image]:
        order = sorted(range(len(self.frames)), key=lambda i: (-self.frames[i][4], -self.frames[i][3]))
        pages: list[list[int]] = []  # per page: [shelfY, shelfH, cursorX]
        page_used: list[int] = []
        for i in order:
            w, h = self.frames[i][3] + PAD, self.frames[i][4] + PAD
            placed = False
            for p, (sy, sh, cx) in enumerate(pages):
                if cx + w <= PAGE and h <= sh:
                    self.frames[i][0:3] = [p, cx, sy]
                    pages[p][2] = cx + w
                    placed = True
                    break
                if sy + sh + h <= PAGE:  # start a new shelf on this page
                    if cx + w > PAGE or h > sh:
                        pages[p] = [sy + sh, h, w]
                        self.frames[i][0:3] = [p, 0, sy + sh]
                        page_used[p] = sy + sh + h
                        placed = True
                        break
            if not placed:
                pages.append([0, h, w])
                page_used.append(h)
                self.frames[i][0:3] = [len(pages) - 1, 0, 0]
        out = []
        for p in range(len(pages)):
            height = page_used[p]
            # Round the page height up to a multiple of 64 to keep it tidy.
            out.append(Image.new('RGBA', (PAGE, min(PAGE, -(-height // 64) * 64)), (0, 0, 0, 0)))
        for i, f in enumerate(self.frames):
            out[f[0]].paste(self.images[i], (f[1], f[2]))
        if self.extrude:
            for i, f in enumerate(self.frames):
                im, page, x, y = self.images[i], out[f[0]], f[1], f[2]
                w, h = im.width, im.height
                if x + w < PAGE:
                    page.paste(im.crop((w - 1, 0, w, h)), (x + w, y))
                if x > 0:
                    page.paste(im.crop((0, 0, 1, h)), (x - 1, y))
                if y + h < page.height:
                    page.paste(im.crop((0, h - 1, w, h)), (x, y + h))
                    if x + w < PAGE:
                        page.paste(im.crop((w - 1, h - 1, w, h)), (x + w, y + h))
                if y > 0:
                    page.paste(im.crop((0, 0, w, 1)), (x, y - 1))
        return out


def load_character(packer: Packer, json_path: str, scale: float, skip_layers: list[str],
                   only_anims: list[str] | None = None, only_dirs: list[str] | None = None,
                   only_layers: list[str] | None = None, merge: list[str] | None = None) -> dict:
    d = json.load(open(json_path))
    base = os.path.dirname(json_path)
    # Extra animations delivered later for the same rig (e.g. the A2 stance idles): same frame and anchor.
    for extra_path in merge or []:
        e = json.load(open(extra_path))
        if (e['frameWidth'], e['frameHeight'], e['anchor']) != (d['frameWidth'], d['frameHeight'], d['anchor']):
            raise SystemExit(f'{extra_path}: frame size or anchor differs from {json_path}')
        ebase = os.path.dirname(extra_path)
        # New layers (e.g. the Hearth Cook's lid) join the rig's layer list.
        names = {l['name'] for l in d['layers']}
        d['layers'] += [l for l in e.get('layers', []) if l['name'] not in names]
        for name, a in e['animations'].items():
            sheets = {k: os.path.join(ebase, v) for k, v in a['sheets'].items()}
            if name in d['animations']:
                # An overlay for an animation the rig has: only new layers, frame for frame.
                main = d['animations'][name]
                if set(sheets) & set(main['sheets']) or a['frames'] != main['frames']:
                    raise SystemExit(f'{extra_path}: animation "{name}" is already in {json_path}')
                main['sheets'] = {**main['sheets'], **sheets}
                continue
            # An animation rendered facing one way only (the intro's tuck faces the camera) keeps one row;
            # the game then uses that row for every direction.
            rows = len(e['directions'])
            d['animations'][name] = {**a, 'sheets': sheets, **({'_rows': rows} if rows != len(d['directions']) else {})}
    fw, fh = d['frameWidth'], d['frameHeight']
    ndir = len(d['directions'])
    sw, sh = round(fw * scale), round(fh * scale)
    sx, sy = sw / fw, sh / fh
    layers = [l for l in sorted(d['layers'], key=lambda l: l['order'])
              if l['name'] not in skip_layers and (not only_layers or l['name'] in only_layers)]
    anims = {}
    for name, a in d['animations'].items():
        if only_anims and name not in only_anims:
            continue
        info = {k: v for k, v in a.items() if k not in ('sheets', 'form', '_rows')}
        rows = a.get('_rows', ndir)
        if a.get('form'):
            info['stance'] = STANCE_IDS.get(a['form'], a['form'])
        if a.get('headTrack'):
            # Pinned hair (Dec 13): where the head's pivot is in each frame, in pack pixels from the feet point,
            # then the roll in degrees and the hair picture's turn and tip indexes (see hair_pin.py).
            ax, ay = d['anchor']['x'], d['anchor']['y']
            info['headTrack'] = [[[round((x - ax) * scale, 2), round((y - ay) * scale, 2), r, yi, pi] for x, y, r, yi, pi in row]
                                 for row in a['headTrack']]
        if name.startswith('pin_p'):
            info['pinOrigin'] = [round(d['anchor']['x'] / fw, 4), round(d['anchor']['y'] / fh, 4)]
        info['layers'] = {}
        for layer in layers:
            sheet = a['sheets'].get(layer['name'])
            if not sheet:
                continue
            if layer['name'] == 'telegraph' and 'telegraphIntensity' not in a:
                continue  # the warning glow only shows during wind-ups and attacks
            im = Image.open(os.path.join(base, sheet)).convert('RGBA')
            ids = []
            for r in range(rows):
                row = []
                if only_dirs and rows == ndir and d['directions'][r] not in only_dirs:
                    ids.append([-1] * a['frames'])  # direction not included in this pack
                    continue
                for c in range(a['frames']):
                    fr = im.crop((c * fw, r * fh, (c + 1) * fw, (r + 1) * fh))
                    row.append(packer.add_scaled(fr, scale))
                ids.append(row)
            if all(i < 0 for row in ids for i in row):
                continue  # this layer is empty in this animation (e.g. the broom outside sweep)
            info['layers'][layer['name']] = ids
        anims[name] = info
    out = {
        'kind': 'character',
        'layerOrder': [l['name'] for l in sorted(d['layers'], key=lambda l: l['order'])],
        'frameWidth': sw,
        'frameHeight': sh,
        'anchor': {'x': round(d['anchor']['x'] * sx, 2), 'y': round(d['anchor']['y'] * sy, 2)},
        'directions': d['directions'],
        'layers': [{k: l[k] for k in ('name', 'tint', 'optional', 'group') if k in l} for l in layers],
        'animations': anims,
    }
    for extra in ('beltStyles', 'enemy', 'name', 'sizeTiles', 'palettes', 'groups'):
        if extra in d:
            out[extra] = d[extra]
    return out


def load_static(packer: Packer, json_path: str, scale: float, only: list[str] | None, inline: dict | None = None,
                only_layers: list[str] | None = None, skip: list[str] | None = None,
                hires: tuple[str, float] | None = None, mul_for: dict | None = None) -> dict:
    # Sharp packs: `hires` = (a static.json of the same sprites rendered k times larger, k). Sprites found there are
    # read from it (stored at scale / k, so they come out the same size); the rest come from the normal file.
    # `mul_for` = {sprite id prefix: mul} for pieces that must stay smaller than the pack's mul (a huge ground).
    if hires:
        hd = json.load(open(hires[0]))['sprites']
        normal = load_static(packer, json_path, scale, [n for n in json.load(open(json_path))['sprites'] if n not in hd and (not only or n in only)] or ['-'],
                             None, only_layers, skip, None, mul_for)
        sharp = load_static(packer, hires[0], scale / hires[1], only, None, only_layers, skip, None, mul_for)
        return {'kind': 'static', 'sprites': {**normal['sprites'], **sharp['sprites']}}
    pack_mul = packer.mul
    # A source may list its sprites inline (B-T3-TUNE-2b: the lid icon came as plain PNGs, no static.json);
    # then "json" is the folder the files are in.
    d = {'sprites': inline} if inline else json.load(open(json_path))
    base = json_path if inline else os.path.dirname(json_path)
    sprites = {}
    for name, s in d['sprites'].items():
        if only and name not in only:
            continue
        # A source may leave some sprites out ("except"), e.g. the old chest once the v2 chest replaces it.
        if skip and name in skip:
            continue
        packer.mul = next((m for pre, m in (mul_for or {}).items() if name.startswith(pre)), pack_mul)
        frames = s.get('frames', 1)
        # Some packs (M7-N1 named-monster) give "frameSize" instead of "size", and no "layers" list
        # (then every file is a layer, in order). A layer whose sheet has a different frame size
        # (e.g. a trail tile) is cut by its own width / frames and its size kept in "layerSizes".
        size = s.get('size') or s.get('frameSize')
        fw = s.get('frameWidth', size[0])
        fh = size[1]
        layers = {}
        layer_sizes = {}
        # A source may keep just some layers (A4-DOJO-ii: day art only, no dusk layers).
        for layer in [l for l in s.get('layers', list(s['files'])) if not only_layers or l in only_layers]:
            im = Image.open(os.path.join(base, s['files'][layer])).convert('RGBA')
            # A sheet with one sprite per row (B15's fx-shapes): "row" picks the sprite's row of frames.
            if 'row' in s:
                im = im.crop((0, s['row'] * fh, im.width, (s['row'] + 1) * fh))
            lw, lh = (fw, fh) if im.size[0] == fw * frames and im.size[1] == fh else (im.size[0] // frames, im.size[1])
            if (lw, lh) != (fw, fh):
                layer_sizes[layer] = [round(lw * scale), round(lh * scale)]
            layers[layer] = [packer.add_scaled(im.crop((c * lw, 0, (c + 1) * lw, lh)), scale) for c in range(frames)]
        sw, sh = round(fw * scale), round(fh * scale)
        info = {k: v for k, v in s.items() if k not in ('files', 'layers', 'size', 'frameSize', 'frameWidth', 'anchorNote', 'groundRect')}
        anchor = s.get('anchorPx', [fw / 2, fh / 2])
        info.update({
            'frameWidth': sw,
            'frameHeight': sh,
            'anchor': [round(anchor[0] * sw / fw, 2), round(anchor[1] * sh / fh, 2)],
            'frames': frames,
            'layers': layers,
        })
        if layer_sizes:
            info['layerSizes'] = layer_sizes
        info.pop('anchorPx', None)
        sprites[name] = info
    packer.mul = pack_mul
    return {'kind': 'static', 'sprites': sprites}


def load_ui(packer: Packer, json_path: str, only: list[str] | None, merge: list[str] | None = None) -> dict:
    """P-MENU2-i: menu art (A-MENU2). Packs each sprite's @2x file untrimmed, so 9-slice edges stay
    exact, and keeps its 1x size, nineSlice [t, r, b, l] (1x) and shadowMargin. Drawn at 0.5 scale.
    A-LEGENDARY-wire: `merge` adds sprites from more sheets in the same format (e.g. the Legendary
    frame); a name in two sheets stops the import. A sheet's `slice` is read as nineSlice."""
    sprites = {}
    for path in [json_path, *(merge or [])]:
        d = json.load(open(path))
        base = os.path.dirname(path)
        for name, s in d['sprites'].items():
            if only and name not in only:
                continue
            if name in sprites:
                raise SystemExit(f'{path}: {name} is already in another sheet')
            stem, ext = os.path.splitext(s['file'])
            im = Image.open(os.path.join(base, stem + '@2x' + ext)).convert('RGBA')
            entry = {'frame': packer.add(im, trim=False), 'size': s['size']}
            if 'slice' in s and 'nineSlice' not in s:
                entry['nineSlice'] = s['slice']
            for k in ('nineSlice', 'shadowMargin'):
                if k in s:
                    entry[k] = s[k]
            sprites[name] = entry
    missing = sorted(set(only or []) - set(sprites))
    if missing:
        raise SystemExit(f'{json_path}: not in the source: {missing}')
    return {'kind': 'ui', 'density': 2, 'sprites': sprites}


def main() -> None:
    cfg = json.load(open(CONFIG))
    STANCE_IDS.update(cfg.get('stanceIds', {}))
    out_dir = rel(cfg['outDir'])
    os.makedirs(out_dir, exist_ok=True)
    # --sharp (Dec 3): builds the sharp copy of every pack that has a "sharp" block, into <outDir>/sharp/.
    # Same ids, sizes and anchors as the normal pack; only the pictures are larger (each frame carries its "res").
    sharp_mode = '--sharp' in sys.argv
    only = [a for a in sys.argv[1:] if a != '--sharp']
    if sharp_mode:
        out_dir = os.path.join(out_dir, 'sharp')
        os.makedirs(out_dir, exist_ok=True)
    for pack_name, pack in cfg['packs'].items():
        if only and pack_name not in only:
            continue
        sharp = pack.get('sharp') if sharp_mode else None
        if sharp_mode and not sharp:
            continue
        scale = pack.get('scale', cfg['scale'])
        packer = Packer()
        packer.extrude = bool(pack.get('extrude'))
        # "mul" (decor v3, Dec 13): this pack is always stored sharp, up to mul times its normal size (never larger
        # than the source); each frame carries its "res" and the game draws it at 1/res, so nothing else changes.
        packer.mul = pack.get('mul', 1.0)
        if sharp:
            packer.mul = sharp['mul']
            pack = {**pack, **({'webpQuality': sharp['webpQuality']} if sharp.get('webpQuality') else {})}
        entries = {}
        for src in pack['sources']:
            path = rel(src['json'])
            if src['type'] == 'character':
                entries[src['id']] = load_character(packer, path, scale, src.get('skipLayers', []),
                                                    src.get('animations'), src.get('directions'),
                                                    src.get('layers'),
                                                    [rel(p) for p in src.get('mergeAnimations', [])])
            elif src['type'] == 'ui':
                entries[src['id']] = load_ui(packer, path, src.get('only'), [rel(p) for p in src.get('mergeSprites', [])])
            else:
                hi = (sharp or {}).get('hires', {}).get(src['id'])
                entries[src['id']] = load_static(packer, path, scale, src.get('only'), src.get('sprites'), src.get('onlyLayers'), src.get('except'),
                                                 (rel(hi['json']), hi['k']) if hi else None, (sharp or {}).get('mulFor') or pack.get('mulFor'))
        pages = packer.pack()
        names = []
        for old in os.listdir(out_dir):
            # Only this pack's own pages (<pack>-<number>): "dojo" must never remove "dojo-az-inside-0".
            stem = old.rsplit('.', 1)[0]
            if stem.startswith(pack_name + '-') and stem[len(pack_name) + 1:].isdigit() and old.endswith(('.png', '.webp')):
                os.remove(os.path.join(out_dir, old))
        for i, page in enumerate(pages):
            # Lossless WebP by default: exact pixels, about 40% smaller than PNG.
            # A pack may set "webpQuality" (lossy, alpha kept exact) when lossless is too big.
            fname = f'{pack_name}-{i}.webp'
            q = pack.get('webpQuality')
            if q:
                page.save(os.path.join(out_dir, fname), quality=q, alpha_quality=100, method=6)
            else:
                page.save(os.path.join(out_dir, fname), lossless=True, method=6)
            names.append(fname)
        meta = {
            'about': 'Made by tools/art-import/import_art.py. Do not edit by hand; re-run the script.',
            'scale': scale,
            # "res" (hero v3, Nov 27): picture pixels per game pixel; the game draws the pack at 1/res.
            **({'res': pack['res']} if pack.get('res') else {}),
            'pages': [f'sharp/{n}' for n in names] if sharp_mode else names,
            'frameFormat': '[page, x, y, w, h, trimX, trimY, fullW, fullH]' + (' + [res]: picture pixels per pack pixel; w and h are picture pixels, the rest pack pixels' if sharp_mode else ''),
            'frames': packer.frames,
            'entries': entries,
        }
        with open(os.path.join(out_dir, pack_name + '.json'), 'w') as f:
            json.dump(meta, f, separators=(',', ':'))
        size = sum(os.path.getsize(os.path.join(out_dir, n)) for n in names)
        print(f'{pack_name}: {len(packer.frames)} frames on {len(pages)} page(s), {size / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
