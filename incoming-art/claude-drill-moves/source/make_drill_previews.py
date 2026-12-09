"""Review previews for the drill art (game look: the layer sheets stacked and tinted the way the game does it).

    python incoming-art/claude-drill-moves/source/make_drill_previews.py --sheets incoming-art/claude-drill-moves/sprites/body-a --out incoming-art/claude-drill-moves/preview

Writes into --out:
  moves/<anim>.gif        every animation at game speed from the front (S), the corner (SE) and the side (E);
                          one-shots hold the finished pose, then replay
  real/<drill>.gif        each technique as "Make it real" (side view): the partner feeds the attack, the hero's steps
                          follow in order, the partner reacts. Kick combos: the hero alone.
  all-final-poses.png     the finished pose of every hero move and partner attack, one contact sheet
  index.html              the review page: every move by name beside Jay's own words for it
"""
import argparse, html, json, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--sheets", required=True); ap.add_argument("--out", required=True)
A = ap.parse_args()
for d in ("moves", "real"):
    os.makedirs(os.path.join(A.out, d), exist_ok=True)
lib_path = os.path.join(HERE, "..", "..", "player-custom", "source", "make_custom_preview.py")
g = {"__name__": "lib"}
sys.argv = ["x", "--sheets", A.sheets, "--out", A.out]
exec(open(lib_path, encoding="utf-8").read().split("# ------------------------------------------------------------------ the full-set review pictures")[0], g)
J, compose, PAL, FW, FH = g["J"], g["compose"], g["PAL"], g["FW"], g["FH"]
ANIMS = J["animations"]
# the reused kata moves (front kick right and left, inside block) come from the approved Hero v3 kata sheets, for the sequences only
KATA_DIR = os.path.join(HERE, "..", "..", "claude-hero-v2", "sprites-kata", os.path.basename(os.path.normpath(A.sheets)))
_kj = json.load(open([os.path.join(KATA_DIR, f) for f in os.listdir(KATA_DIR) if f.endswith(".json")][0]))
REUSED = {}
for _k in ("kata_rear_leg_front_kick", "kata_rear_leg_front_kick_left", "kata_inside_block"):
    _a = dict(_kj["animations"][_k])
    _a["sheets"] = {l: os.path.relpath(os.path.join(KATA_DIR, f), A.sheets) for l, f in _a["sheets"].items()}
    REUSED[_k] = _a
HERO = dict(skin=PAL["skin"][2], hair=PAL["hair"][1], gi=PAL["gi"][0], face="face-01", hairStyle="hair-02", belt="Orange")
MATE = dict(skin=PAL["skin"][5], hair=PAL["hair"][0], gi=PAL["gi"][3], face="face-03", hairStyle="hair-05", belt="Yellow")
BG = (0x2f, 0x2a, 0x3d, 255)
PPT = FW / 1.6                                   # pixels per tile
DIST = 0.9                                       # the partner stands this far ahead (make_drill_moves.PARTNER_DISTANCE)
HOLD_MS = 900

# Jay's words (docs/curriculum.md, docs/self-defense.md) for each move, and where it is used.
DRILLS = {
    "kick-1": ("Kick Combo 1", None, ["front-kick", "front-kick-left", "inside-kick", "outside-kick", "spin-kick-planted"],
               "Kick combo 1: front kick, front kick, inside kick, outside kick, spinning outside kick (spin kick)."),
    "kick-2": ("Kick Combo 2", None, ["front-kick", "front-kick-left", "inside-kick", "outside-kick", "spin-kick-planted", "jump-spin-kick", "jump-spin-kick", "jump-spin-kick"],
               "Kick combo 2: same as 1 with an additional 3 jumping spin kicks."),
    "kick-3": ("Kick Combo 3", None, ["front-kick", "front-kick-left", "inside-kick", "outside-kick", "spin-kick-planted", "jump-spin-kick", "jump-spin-kick", "jump-spin-kick", "round-kick", "butterfly-kick"],
               "Kick combo 3: same as 2 with an additional round kick and tornado kick (we call it butterfly kick)."),
    "defense-1": ("Self-Defense #1", "partner_jab", ["parry", "outside-block", "side-step", "double-punch-side"], "A punch. Parry, block, step to the side, double punch."),
    "defense-3": ("Self-Defense #3", "partner_hook_punch", ["inside-block-right", "spin-left", "back-fist-left"], "Hook punch. Step across the center line with an inside block, spin, back fist."),
    "defense-4": ("Self-Defense #4", "partner_reach", ["outside-block", "double-punch-low", "punch-high"], "Straight reach for the throat. Step forward with an outside block, double punch to the solar plexus, step and punch high to the face."),
    "defense-5": ("Self-Defense #5", "partner_hook_punch", ["inside-block", "spin-elbow", "back-fist"], "Hook punch. Like #3: step across the center line, inside block, spin with an elbow, step out, finish with a back fist."),
    "defense-6": ("Self-Defense #6", "partner_hook_punch", ["outside-block", "arm-wrap", "chin-strike", "hook-punch", "elbow"], "Hook punch. Step and meet it with an outside block, wrap the arm, strike up under the chin to the bridge of the nose, hook punch to the cheek, bring the elbow back to strike the other side."),
    "defense-7": ("Self-Defense #7", "partner_hook_punch", ["outside-block", "arm-wrap", "palm-heel"], "Hook punch. Step and outside block, wrap and trap the arm, palm heel to the nose."),
    "defense-8": ("Self-Defense #8", "partner_hook_punch", ["block-strike-low"], "Hook punch. Step out with an outside block, striking the solar plexus at the same moment."),
    "defense-9": ("Self-Defense #9", "partner_hook_punch", ["block-strike-high"], "Hook punch. Step out with an outside block, attacking the nose at the same moment."),
    "defense-10": ("Self-Defense #10", "partner_hook_punch", ["side-step", "knifehand-block", "grab", "back-fist"], "Hook punch. Step to the side, double knifehand block, grab the arm with the left hand, right back fist."),
    "defense-11": ("Self-Defense #11", "partner_hook_punch", ["outside-block", "osotogari", "rib-punch"], "Hook punch. Outside block, osotogari, punch to the ribs."),
    "defense-12": ("Self-Defense #12", "partner_hook_punch", ["outside-block", "osotogari", "rib-punch", "stomp"], "Hook punch. Outside block, osotogari, punch to the ribs, stomp to the ribs."),
    "defense-13": ("Self-Defense #13", "partner_stick_swing", ["fighting-stance", "inside-kick", "spin", "side-kick"], "A weapon coming toward the student. Jump to a fighting stance, inside kick the weapon, spin, side kick to the solar plexus."),
    "defense-14": ("Self-Defense #14", "partner_stick_swing", ["fighting-stance", "inside-kick", "spin", "spin-kick"], "A weapon coming toward the student. Jump to a fighting stance, inside kick the weapon, turn, spin kick toward the head."),
    "defense-15": ("Self-Defense #15", "partner_jab", ["side-step", "parry", "outside-block", "double-punch"], "Straight jab. Step to the side, parry, outside block, double punch to the head."),
}
KATA = {"front-kick": "kata_rear_leg_front_kick", "front-kick-left": "kata_rear_leg_front_kick_left", "inside-block": "kata_inside_block"}   # reused kata art
STRIKES = {"double-punch", "double-punch-side", "back-fist-left", "double-punch-low", "punch-high", "back-fist", "spin-elbow", "chin-strike", "hook-punch", "elbow", "palm-heel",
           "block-strike-low", "block-strike-high", "side-kick", "spin-kick", "spin-kick-planted"}
THROWS = {"osotogari"}
FLOOR = {"rib-punch", "stomp"}

MOVE_WORDS = {   # move id -> where Jay names it
    "spin-kick-planted": "Kick combo 1 (Jay, Dec 9): after the outside kick the leg retracts behind to the rear-left diagonal; once it plants, the spin kick",
    "double-punch-side": "#1, #2 (Jay, Dec 9): the double punch goes to the side (kidneys and ribs), not the front",
    "inside-block-right": "#3 (Jay, Dec 9): the inside block is with the RIGHT hand and goes across the body",
    "spin-left": "#3 (Jay, Dec 9): then the spin completes (the block starts the turn, so it turns to the left)",
    "back-fist-left": "#3 (Jay, Dec 9): the back fist is thrown with the LEFT hand",
    "inside-kick": "Kick combo 1 (inside kick); #13, #14 (inside kick the weapon)", "outside-kick": "Kick combo 1 (outside kick)",
    "spin-kick": "Kick combo 1: \"spinning outside kick (spin kick)\"; #14 (spin kick toward the head)", "jump-spin-kick": "Kick combo 2: \"3 jumping spin kicks\"",
    "round-kick": "Kick combo 3 (round kick; Jay, Dec 9: it lands across the centre line on the left side)", "butterfly-kick": "Kick combo 3: \"tornado kick (we call it butterfly kick)\"; Jay, Dec 9: turn the opposite way from the spin kicks, chamber the left knee at the opponent, jump, inside kick with the right leg", "side-kick": "#13: \"side kick to the solar plexus\"",
    "parry": "#1, #2, #15 (parry; Jay, Dec 9: across the body, pushing the attacker's arm to the attacker's outside)", "side-step": "#1, #2, #15 (step to the side); #10", "double-punch": "#1, #2 (double punch); #15: \"double punch to the head\"",
    "double-punch-low": "#4: \"double punch to the solar plexus\"", "punch-high": "#4: \"step and punch high to the face\"",
    "outside-block": "#4, #6-#9, #11, #12, #15 (outside block); #1 \"block\" (not named: drafted as an outside block)", "spin": "#13 (spin); #14 (turn)",
    "back-fist": "#5 (back fist); #10: \"right back fist\"", "spin-elbow": "#5: \"spin with an elbow\"", "arm-wrap": "#6: \"wrap the arm\"; #7: \"wrap and trap the arm\"",
    "chin-strike": "#6: \"strike up under the chin to the bridge of the nose\"", "hook-punch": "#6: \"hook punch to the cheek\"",
    "elbow": "#6: \"bring the elbow back to strike the other side\"", "palm-heel": "#7: \"palm heel to the nose\"",
    "block-strike-low": "#8: \"outside block, striking the solar plexus at the same moment\"", "block-strike-high": "#9: \"outside block, attacking the nose at the same moment\"",
    "knifehand-block": "#10: \"double knifehand block\"", "grab": "#10: \"grab the arm with the left hand\"", "osotogari": "#11, #12 (osotogari)",
    "rib-punch": "#11, #12 (punch to the ribs)", "stomp": "#12: \"stomp to the ribs\"", "fighting-stance": "#13, #14: \"jump to a fighting stance\"",
}
PARTNER_WORDS = {
    "partner_jab": "#1, #2: \"a punch\"; #15: \"straight jab\"", "partner_hook_punch": "#3, #5-#12: \"hook punch\"", "partner_reach": "#4: \"straight reach for the throat\"",
    "partner_stick_swing": "#13, #14: \"a weapon coming toward the student\" (shown as a padded training stick)", "partner_low_kick": "Kata Make it real: an attacker kicks at the hero's side",
    "partner_overhead": "Kata Make it real: an attack from above, answered by a high block", "partner_flinch": "Reaction to a strike", "partner_stagger": "Reaction to a bigger strike",
    "partner_fall": "Reaction to a throw (#11, #12)", "partner_get_up": "After the fall, before the bow",
}


def anim_of(move):
    return KATA.get(move, "drill_" + move.replace("-", "_"))


def crop(im, top=30, bottom=16):
    return im.crop((0, top, im.width, im.height - bottom))


def frames_of(anim):
    return ANIMS[anim]["frames"] if anim in ANIMS else 0


def seq_anims():
    """During the sequences the reused kata moves are looked up like drill moves."""
    ANIMS.update(REUSED)


def gif(path, frames, durs):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True)


# ------------------------------------------------------------------ one GIF per animation
DIRS = ["S", "SE", "E"]
finals = []
for anim, info in ANIMS.items():
    n, fps = info["frames"], info["fps"]
    frames, durs = [], []
    ch = MATE if anim.startswith("partner_") else HERO
    for f in range(n):
        cells = [crop(compose(ch, anim, d, f)) for d in DIRS]
        w, h = cells[0].size
        c = Image.new("RGBA", (w * len(DIRS), h + 18), BG)
        dr = ImageDraw.Draw(c)
        dr.text((6, 3), f"{anim}   {f + 1}/{n}", fill=(255, 220, 120, 255))
        for i, im in enumerate(cells):
            c.alpha_composite(im, (i * w, 18))
        frames.append(c.convert("RGB").quantize(colors=128))
        durs.append(int(round(1000 / fps / 10)) * 10 + (HOLD_MS if f == n - 1 else 0))
    gif(os.path.join(A.out, "moves", anim + ".gif"), frames, durs)
    shown = info.get("keyFrames", {}).get("impact", n) - 1 if any(k in anim for k in ("kick", "partner_jab", "hook", "reach", "stick", "overhead")) else n - 1
    if anim not in ("partner_flinch", "partner_stagger", "partner_get_up"):
        finals.append((anim, [crop(compose(ch, anim, d, min(shown, n - 1))) for d in DIRS]))
    print("gif", anim, flush=True)

w, h = finals[0][1][0].size
cols = 2
rows = (len(finals) + cols - 1) // cols
sheet = Image.new("RGBA", (cols * (200 + w * 3), rows * h), BG)
dr = ImageDraw.Draw(sheet)
for i, (anim, cells) in enumerate(finals):
    x0, y0 = (i % cols) * (200 + w * 3), (i // cols) * h
    dr.text((x0 + 8, y0 + h // 2), anim, fill=(255, 220, 120, 255))
    for j, c in enumerate(cells):
        sheet.alpha_composite(c, (x0 + 200 + j * w, y0))
sheet.convert("RGB").save(os.path.join(A.out, "all-final-poses.png"))


# ------------------------------------------------------------------ Make it real sequences (side view)
def side_pair(hanim, hf, panim, pf, slide=0.0, hero_dx=0.0):
    off = int(round((DIST - slide) * PPT))
    c = Image.new("RGBA", (FW + int(DIST * PPT), FH), BG)
    if panim in ANIMS:
        c.alpha_composite(compose(MATE, panim, "W", pf), (off, 0))
    if hanim in ANIMS:
        c.alpha_composite(compose(HERO, hanim, "E", hf), (int(hero_dx * PPT), 0))
    return crop(c)


def sequence(did):
    name, attack, steps, words = DRILLS[did]
    out, durs = [], []

    def add(im, ms, label):
        im = im.copy()
        ImageDraw.Draw(im).text((6, 3), f"{name}: {label}", fill=(255, 220, 120, 255))
        out.append(im.convert("RGB").quantize(colors=128))
        durs.append(ms)

    hero_still = ("drill_fighting_stance", 0) if attack == "partner_stick_swing" else ("drill_parry", 0)
    pstate = ("partner_jab", 0) if attack else (None, 0)
    if attack:
        for f in range(frames_of(attack)):
            add(side_pair(hero_still[0], hero_still[1], attack, f), 50, "the attack")
        pstate = (attack, frames_of(attack) - 1)
    slide = 0.0
    for k, mv in enumerate(steps):
        a = anim_of(mv)
        if a not in ANIMS:
            add(side_pair(hero_still[0], hero_still[1], *pstate, slide=slide), 600, f"{mv} (not rendered)")
            continue
        n = frames_of(a)
        react = None
        if attack and mv in STRIKES:
            react = "partner_flinch" if k < len(steps) - 1 else "partner_stagger"
        if attack and mv in THROWS:
            react = "partner_fall"
        if mv in FLOOR:
            slide = DIST + 0.2 - 0.52       # the partner's ribs (0.2 behind its spot when lying) end 0.52 tiles ahead
        imp = ANIMS[a].get("keyFrames", {}).get("impact", n)
        for f in range(n):
            ps = pstate
            if react and f + 1 >= imp:
                rn = frames_of(react)
                rf = min(f + 1 - imp, rn - 1)
                ps = (react, rf)
            add(side_pair(a, f, *ps, slide=slide), 50, mv.replace("-", " "))
        if react:
            rn = frames_of(react)
            for rf in range(n - imp + 1, rn):
                add(side_pair(a, n - 1, react, rf, slide=slide), 50, mv.replace("-", " "))
            pstate = (react, rn - 1) if react == "partner_fall" else (attack, 0)
        elif attack and pstate[0] == attack:
            pstate = (attack, 0)                          # once the first step has met it, the partner is back in the guard
        for _ in range(6):
            add(side_pair(a, n - 1, *pstate, slide=slide), 50, mv.replace("-", " "))
        hero_still = (a, n - 1)
    durs[-1] += 1200
    gif(os.path.join(A.out, "real", did + ".gif"), out, durs)
    print("real", did, flush=True)


seq_anims()
for did in DRILLS:
    sequence(did)
for _k in REUSED:
    del ANIMS[_k]

# ------------------------------------------------------------------ the review page
moves_meta = json.load(open(os.path.join(HERE, "moves.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "moves.json")) else {}
rows = []
for anim, info in ANIMS.items():
    mid = anim.replace("drill_", "").replace("_", "-") if anim.startswith("drill_") else anim
    words = MOVE_WORDS.get(mid) or PARTNER_WORDS.get(anim, "")
    rows.append(f"""<section><h3>{html.escape(anim)}</h3><p class=w><b>Jay's words:</b> {html.escape(words)}</p>
<p class=n><b>What the animation shows:</b> {html.escape(info.get('note', ''))}<br><span class=m>{info['frames']} frames at {info['fps']} fps ({info['durationSec']} s){', holds the last frame' if info.get('holdLastFrame') else ''}</span></p>
<img loading=lazy src="moves/{anim}.gif" alt="{html.escape(anim)}"></section>""")
real = []
for did, (name, attack, steps, words) in DRILLS.items():
    real.append(f"""<section><h3>{html.escape(name)}</h3><p class=w><b>Jay's words:</b> {html.escape(words)}</p>
<p class=n><b>Steps tapped:</b> {html.escape(', '.join(steps))}{'' if not attack else ' (partner: ' + attack + ')'}</p><img loading=lazy src="real/{did}.gif" alt="{html.escape(name)}"></section>""")
page = f"""<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Drill Moves Review</title><style>
:root{{--bg:#f6f1e7;--ink:#241c2e;--card:#fff;--soft:#6b5d55;--accent:#8a3a26}}
@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{--bg:#1d1a24;--ink:#eee6da;--card:#2a2533;--soft:#b9ab9f;--accent:#e9a07a}}}}
:root[data-theme=dark]{{--bg:#1d1a24;--ink:#eee6da;--card:#2a2533;--soft:#b9ab9f;--accent:#e9a07a}}
body{{background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,sans-serif;margin:0;padding:16px;max-width:1100px;margin:auto}}
h1{{font-size:1.5rem;margin:.2em 0}} h2{{margin-top:1.6em;color:var(--accent)}} h3{{margin:.2em 0;font-family:ui-monospace,monospace;font-size:1rem}}
section{{background:var(--card);border-radius:10px;padding:12px;margin:12px 0}} img{{max-width:100%;height:auto;image-rendering:pixelated;border-radius:6px}}
.w{{margin:.3em 0}} .n{{margin:.3em 0;color:var(--soft)}} .m{{font-size:.85em}}
</style></head><body>
<h1>Drill moves: waiting for Jay's OK</h1>
<p>Every animation for the Action Zone practice drills (self-defense #1-15, kick combos 1-3) and the training partner, made from the
same Blender hero as the kata moves. Nothing here is in the game yet. Each move shows Jay's own words beside the animation
(front, corner and side views, game speed). Further down, each technique plays as <b>Make it real</b> with the partner.
Self-defense #2 is #1 mirrored. The front kicks (right, then left) and the #5 inside block are the approved kata art.</p>
<p><img src="all-final-poses.png" alt="every finished pose"></p>
<h2>Make it real: each technique in order</h2>{''.join(real)}
<h2>Every move</h2>{''.join(rows)}
</body></html>"""
open(os.path.join(A.out, "index.html"), "w", encoding="utf-8", newline="\n").write(page)
print("saved", os.path.join(A.out, "index.html"))
