"""One page to review everything: self-defense #1-30 (the drill art as it is now beside the version made from Jay's
videos) and kick combos 1-4 (the same, with a third view from the side, the way Jay filmed them). One self-contained HTML file, no video in it.

    python make_viewer.py --stills <dir of preview_stills.py pictures> --out preview/all-moves.html [--scale 0.6]
"""
import argparse, base64, json, os, re, cv2, numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("--stills", required=True); ap.add_argument("--out", required=True); ap.add_argument("--scale", type=float, default=0.6)
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
T = {k: v for k, v in json.load(open(os.path.join(HERE, "techniques.json"))).items() if not k.startswith("_")}
KEY = lambda n: {"inside-block": "kata_inside_block", "front-kick": "kata_rear_leg_front_kick", "front-kick-left": "kata_rear_leg_front_kick_left"}.get(n, "drill_" + n.replace("-", "_"))
K1 = ["front-kick", "front-kick-left", "inside-kick", "outside-kick", "spin-kick-planted"]
COMBOS = {"1": (K1, "Front kick, front kick, inside kick, outside kick, spinning outside kick (spin kick)."),
          "2": (K1 + ["jump-spin-kick"] * 3, "Same as 1 with an additional 3 jumping spin kicks."),
          "3": (K1 + ["jump-spin-kick"] * 3 + ["round-kick", "butterfly-kick"], "Same as 2 with an additional round kick and tornado kick (butterfly kick).")}
COMBOS["4"] = (["side-kick", "side-kick", "round-kick", "spin-kick-planted", "round-kick", "spin-kick-planted"], "Look right, step behind side kick; look left, step behind side kick; left leg round house; right leg spin kick; right leg round kick; left leg spin kick.")
NEWK = {k: ["smooth_kick_" + k] for k in "1234"}
words = {}
for l in open(os.path.join(ROOT, "docs", "self-defense.md"), encoding="utf-8"):
    m = re.match(r"\| (\d+) \| [^|]+\| ([^|]+)\| ([^|]+)\|", l)
    if m:
        words[m.group(1)] = m.group(3).strip()


def frames_of(anim, d):
    fs = [f for f in os.listdir(A.stills) if f.startswith(anim + "__" + d + "__")]
    fs.sort(key=lambda f: int(re.findall(r"__(\d+)\.png", f)[0]))
    out = []
    for f in fs:
        im = cv2.imread(os.path.join(A.stills, f), cv2.IMREAD_UNCHANGED)
        out.append(cv2.resize(im, (int(im.shape[1] * A.scale), int(im.shape[0] * A.scale)), interpolation=cv2.INTER_AREA))
    return out


def atlas(frames, cols=12):
    h, w = frames[0].shape[:2]; rows = (len(frames) + cols - 1) // cols
    sheet = np.zeros((rows * h, cols * w, 4), np.uint8)
    for i, f in enumerate(frames):
        sheet[(i // cols) * h:(i // cols) * h + h, (i % cols) * w:(i % cols) * w + w] = f
    ok, buf = cv2.imencode(".webp", sheet, [cv2.IMWRITE_WEBP_QUALITY, 78])
    return dict(src="data:image/webp;base64," + base64.b64encode(buf).decode(), w=w, h=h, cols=cols, n=len(frames))


def chain(names, d):
    out = []
    for nm in names:
        fs = frames_of(KEY(nm), d)
        out += fs + [fs[-1]] * 4                          # a short hold between the steps, as when tapping through
    return atlas(out)


items = []
for k, c in T.items():
    items.append(dict(id="d" + k, name="Self-Defense #" + k, words=words.get(k, ""), newFps=30,
                      views=[dict(label=lab, old=chain(c["old"].split(","), d) if c["old"] else None, new=atlas(frames_of("smooth_defense_" + k, d))) for d, lab in (("S", "From the front"), ("SW", "From the corner"))]))
    print("defense", k)
for k, (names, w) in COMBOS.items():
    items.append(dict(id="k" + k, name="Kick Combo " + k, words=w, newFps=30,
                      views=[dict(label=lab, old=chain(names, d) if frames_of(KEY(names[0]), d) else None, new=atlas(sum((frames_of(a, d) for a in NEWK[k]), [])) if all(frames_of(a, "S") for a in NEWK[k]) else None) for d, lab in (("E", "From the side, as you filmed it"), ("S", "From the front"), ("SW", "From the corner"))]))
    print("combo", k)
HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dojo Ascent: practice moves review</title>
<style>
body{margin:0;background:#211d2b;color:#f3efe6;font:16px/1.4 system-ui,sans-serif;padding:14px}
h1{font-size:20px;margin:0 0 4px} p{margin:4px 0 10px;color:#cfc8ba;max-width:60em}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 12px}
button{font:inherit;padding:11px 15px;border-radius:10px;border:2px solid #6d6580;background:#2f2a3d;color:#f3efe6}
button.on{background:#e8b84a;border-color:#e8b84a;color:#1b1722;font-weight:700}
.grid{display:grid;gap:10px;grid-template-columns:repeat(2,minmax(0,1fr));max-width:820px}
.cell{background:#2f2a3d;border-radius:12px;padding:8px;text-align:center}.cell b{display:block;margin-bottom:4px}.cell small{color:#b9b1c7}
canvas{width:100%;height:auto;display:block;border-radius:8px;background:#3a3350}
#words{font-style:italic} .note{color:#e8b84a}
</style></head><body>
<h1>Practice moves: self-defense 1-30 and kick combos 1-4</h1>
<p>Tap a move. "Now" is the practice art as it is today (#16-30 have none yet). "New" is made from your video. Quick white test pictures, not the finished art.</p>
<div class="bar" id="menu"></div>
<h1 id="name"></h1><p id="words"></p><p class="note" id="note"></p>
<div class="bar"><button data-s="1" class="on">Normal speed</button><button data-s="0.5">Half speed</button><button data-s="0.25">Quarter speed</button><button id="pause">Pause</button></div>
<div class="grid" id="grid"></div>
<script>
const D=__DATA__;let speed=1,paused=false,clock=0,last=performance.now(),items=[];
const grid=document.getElementById('grid'),menu=document.getElementById('menu');
function add(title,sub,a,fps){const c=document.createElement('div');c.className='cell';c.innerHTML='<b>'+title+'</b>';
 const cv=document.createElement('canvas');cv.width=a.w;cv.height=a.h;c.appendChild(cv);const s=document.createElement('small');s.textContent=sub;c.appendChild(s);grid.appendChild(c);
 const im=new Image();im.src=a.src;items.push({cv,ctx:cv.getContext('2d'),im,a,fps});}
function show(it){grid.innerHTML='';items=[];clock=0;document.getElementById('name').textContent=it.name;document.getElementById('words').textContent=it.words;
 document.getElementById('note').textContent=it.views[0].new?'':'Not remade yet: this is the practice art as it is today.';
 grid.style.gridTemplateColumns=it.views[0].new?'repeat(2,minmax(0,1fr))':'repeat(2,minmax(0,1fr))';
 it.views.forEach(v=>{if(v.old)add('Now',v.label,v.old,20);if(v.new){add('New, from your video',v.label,v.new,it.newFps);if(!v.old&&it.views.some(x=>x.old)){const c=grid.lastChild;c.style.gridColumn='1/-1';const cv=c.querySelector('canvas');cv.style.maxWidth='50%';cv.style.margin='0 auto';}}});
 document.querySelectorAll('#menu button').forEach(b=>b.classList.toggle('on',b.dataset.id===it.id));}
D.forEach(it=>{const b=document.createElement('button');b.textContent=it.name.replace('Self-Defense ','').replace('Kick Combo ','Kicks ');b.dataset.id=it.id;b.onclick=()=>show(it);menu.appendChild(b);});
function tick(now){if(!paused)clock+=(now-last)/1000*speed;last=now;
 for(const it of items){const len=it.a.n/it.fps+1.0;const t=clock%len;const f=Math.min(it.a.n-1,Math.floor(t*it.fps));
  it.ctx.clearRect(0,0,it.a.w,it.a.h);it.ctx.drawImage(it.im,(f%it.a.cols)*it.a.w,Math.floor(f/it.a.cols)*it.a.h,it.a.w,it.a.h,0,0,it.a.w,it.a.h);}
 requestAnimationFrame(tick);}
show(D[0]);requestAnimationFrame(tick);
document.querySelectorAll('button[data-s]').forEach(b=>b.onclick=()=>{speed=+b.dataset.s;document.querySelectorAll('button[data-s]').forEach(x=>x.classList.toggle('on',x===b));});
document.getElementById('pause').onclick=e=>{paused=!paused;e.target.textContent=paused?'Play':'Pause';};
</script></body></html>""".replace("__DATA__", json.dumps(items))
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
open(A.out, "w", encoding="utf-8", newline="\n").write(HTML)
print("wrote", A.out, round(len(HTML) / 1e6, 2), "MB")
