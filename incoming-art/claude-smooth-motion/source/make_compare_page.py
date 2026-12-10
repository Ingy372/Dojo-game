"""Builds the side-by-side review page for the smooth motion sample: the drill art as it is now beside the version
made from Jay's video, each playing at its own real speed, with slow motion buttons. One self-contained HTML file.

    python make_compare_page.py --stills <dir of preview_stills.py pictures> --curves <dump from make_from_track.py>
        --out preview/defense-1-compare.html [--video <Jay's video> --title "..."]

--video adds a third column with the matching moment of Jay's video. That page is for Jay's own PC only: never commit it.
"""
import argparse, base64, json, os, re, cv2, numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("--stills", required=True); ap.add_argument("--curves", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--new", default="smooth_defense_1")
ap.add_argument("--old", default="drill_parry,drill_outside_block,drill_side_step,drill_double_punch_side")
ap.add_argument("--old-shift-after", default="drill_side_step:0.32")     # tiles the hero has stepped to his left
ap.add_argument("--video", default=""); ap.add_argument("--title", default="Self-Defense #1")
A = ap.parse_args()
VIEWS = [("S", "From the front", 0.0), ("SW", "From the corner", -45.0)]
PPT = None


def frames_of(anim, d):
    fs = [f for f in os.listdir(A.stills) if f.startswith(anim + "__" + d + "__")]
    fs.sort(key=lambda f: int(re.findall(r"__(\d+)\.png", f)[0]))
    return [cv2.imread(os.path.join(A.stills, f), cv2.IMREAD_UNCHANGED) for f in fs]


def shift(im, dx, dy):
    out = np.zeros_like(im)
    h, w = im.shape[:2]
    xs, xd = (0, dx) if dx >= 0 else (-dx, 0); ys, yd = (0, dy) if dy >= 0 else (-dy, 0)
    out[yd:h - ys, xd:w - xs] = im[ys:h - yd, xs:w - xd]
    return out


def atlas(frames, cols=12, fmt=".webp"):
    h, w = frames[0].shape[:2]
    rows = (len(frames) + cols - 1) // cols
    sheet = np.zeros((rows * h, cols * w, frames[0].shape[2]), np.uint8)
    for i, f in enumerate(frames):
        sheet[(i // cols) * h:(i // cols) * h + h, (i % cols) * w:(i % cols) * w + w] = f
    ok, buf = cv2.imencode(fmt, sheet, [cv2.IMWRITE_WEBP_QUALITY, 82] if fmt == ".webp" else [cv2.IMWRITE_JPEG_QUALITY, 72])
    mime = "image/webp" if fmt == ".webp" else "image/jpeg"
    return dict(src="data:%s;base64,%s" % (mime, base64.b64encode(buf).decode()), w=w, h=h, cols=cols, n=len(frames))


panels = []
curves = json.load(open(A.curves))
for d, label, ang in VIEWS:
    new = frames_of(A.new, d)
    w = new[0].shape[1]; ppt = w / 2.4
    old = []; sx = sy = 0
    after, tiles = A.old_shift_after.split(":"); tiles = float(tiles)
    for name in A.old.split(","):
        fs = [shift(f, sx, sy) for f in frames_of(name, d)]
        old += fs + [fs[-1]] * 4                          # a short hold between the steps, as when tapping through
        if name == after:
            a = np.radians(ang)
            sx = int(round(tiles * np.cos(a) * ppt)); sy = int(round(-tiles * np.sin(a) * 0.574 * ppt))
    panels.append(dict(view=label, old=atlas(old), new=atlas(new)))
video = None
if A.video:
    cap = cv2.VideoCapture(A.video); vf = []
    h = panels[0]["new"]["h"]
    for r in curves["frames"]:
        cap.set(cv2.CAP_PROP_POS_MSEC, r["src_t"] * 1000); ok, f = cap.read()
        vf.append(cv2.resize(f, (int(f.shape[1] * h / f.shape[0]), h)))
    video = atlas(vf, fmt=".jpg")

DATA = json.dumps(dict(panels=panels, video=video, oldFps=20, newFps=curves["fps"]))
HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__: now and new</title>
<style>
body{margin:0;background:#211d2b;color:#f3efe6;font:16px/1.4 system-ui,sans-serif;padding:14px}
h1{font-size:20px;margin:0 0 4px} p{margin:4px 0 12px;color:#cfc8ba;max-width:60em}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 14px}
button{font:inherit;padding:12px 18px;border-radius:10px;border:2px solid #6d6580;background:#2f2a3d;color:#f3efe6}
button.on{background:#e8b84a;border-color:#e8b84a;color:#1b1722;font-weight:700}
.grid{display:grid;gap:10px;grid-template-columns:repeat(__COLS__,minmax(0,1fr));max-width:1100px}
.cell{background:#2f2a3d;border-radius:12px;padding:8px;text-align:center}
.cell b{display:block;margin-bottom:4px} .cell small{color:#b9b1c7}
canvas{width:100%;height:auto;display:block;border-radius:8px;background:#3a3350}
</style></head><body>
<h1>__TITLE__: how it looks now, and the new way</h1>
<p>Left: the practice art as it is today (typed-in poses, 20 pictures a second). Right: made from your video (your real movement, 30 pictures a second). The hero is plain white here because this is a quick test render. Tap a speed to slow it down.</p>
<div class="bar"><button data-s="1" class="on">Normal speed</button><button data-s="0.5">Half speed</button><button data-s="0.25">Quarter speed</button><button id="pause">Pause</button></div>
<div class="grid" id="grid"></div>
<script>
const D=__DATA__;let speed=1,paused=false,clock=0,last=performance.now();
const grid=document.getElementById('grid');const items=[];
function add(title,sub,a,fps,follow){const c=document.createElement('div');c.className='cell';c.innerHTML='<b>'+title+'</b>';
 const cv=document.createElement('canvas');cv.width=a.w;cv.height=a.h;c.appendChild(cv);const s=document.createElement('small');s.textContent=sub;c.appendChild(s);grid.appendChild(c);
 const im=new Image();im.src=a.src;items.push({cv,ctx:cv.getContext('2d'),im,a,fps,follow});}
D.panels.forEach(p=>{add('Now','"'+p.view+'"',p.old,D.oldFps);add('New, from your video',p.view,p.new,D.newFps);
 if(D.video){add('Your video','the same moment',D.video,D.newFps);}});
function tick(now){if(!paused)clock+=(now-last)/1000*speed;last=now;
 for(const it of items){const len=it.a.n/it.fps+1.0;const t=clock%len;const f=Math.min(it.a.n-1,Math.floor(t*it.fps));
  it.ctx.clearRect(0,0,it.a.w,it.a.h);it.ctx.drawImage(it.im,(f%it.a.cols)*it.a.w,Math.floor(f/it.a.cols)*it.a.h,it.a.w,it.a.h,0,0,it.a.w,it.a.h);}
 requestAnimationFrame(tick);}
requestAnimationFrame(tick);
document.querySelectorAll('button[data-s]').forEach(b=>b.onclick=()=>{speed=+b.dataset.s;document.querySelectorAll('button[data-s]').forEach(x=>x.classList.toggle('on',x===b));});
document.getElementById('pause').onclick=e=>{paused=!paused;e.target.textContent=paused?'Play':'Pause';};
</script></body></html>"""
HTML = HTML.replace("__TITLE__", A.title).replace("__COLS__", "3" if video else "2").replace("__DATA__", DATA).replace('\'"\'+p.view+\'"\'', "p.view")
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
open(A.out, "w", encoding="utf-8", newline="\n").write(HTML)
print("wrote", A.out, round(len(HTML) / 1e6, 2), "MB")
