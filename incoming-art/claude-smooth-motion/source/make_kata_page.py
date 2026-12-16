"""Builds the review page for a whole kata made from a filmed take: the hero doing the kata from the front and from the
corner, with slow motion buttons and a move counter. One self-contained HTML file that opens on a phone.

    python make_kata_page.py --stills <dir of preview_stills.py pictures> --curves <dump from make_from_track.py>
        --anim smooth_kata_bf1 --title "Basic Form 1" --moves 6.02,7.60,... --out preview/kata-basic-form-1.html

--moves are the source times each move lands (the same times as --strikes), so the page can show "Move 7 of 20".
A kata is far too long for one picture sheet, so the pictures are packed in sheets of 60.
"""
import argparse, base64, json, os, re, cv2, numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("--stills", required=True); ap.add_argument("--curves", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--anim", required=True); ap.add_argument("--title", required=True); ap.add_argument("--moves", default="")
ap.add_argument("--width", type=int, default=272); ap.add_argument("--quality", type=int, default=68)
A = ap.parse_args()
VIEWS = [("S", "From the front"), ("SW", "From the corner")]
COLS, PER = 10, 60


def frames_of(d):
    fs = [f for f in os.listdir(A.stills) if f.startswith(A.anim + "__" + d + "__")]
    fs.sort(key=lambda f: int(re.findall(r"__(\d+)\.png", f)[0]))
    out = []
    for f in fs:
        im = cv2.imread(os.path.join(A.stills, f), cv2.IMREAD_UNCHANGED)
        out.append(cv2.resize(im, (A.width, int(round(im.shape[0] * A.width / im.shape[1]))), interpolation=cv2.INTER_AREA))
    return out


def sheets(frames):
    h, w = frames[0].shape[:2]; out = []
    for i in range(0, len(frames), PER):
        part = frames[i:i + PER]; rows = (len(part) + COLS - 1) // COLS
        sheet = np.zeros((rows * h, COLS * w, 4), np.uint8)
        for k, f in enumerate(part):
            sheet[(k // COLS) * h:(k // COLS) * h + h, (k % COLS) * w:(k % COLS) * w + w] = f
        ok, buf = cv2.imencode(".webp", sheet, [cv2.IMWRITE_WEBP_QUALITY, A.quality])
        out.append("data:image/webp;base64," + base64.b64encode(buf).decode())
    return dict(src=out, w=w, h=h, n=len(frames))


curves = json.load(open(A.curves)); src_t = [r["src_t"] for r in curves["frames"]]
lands = []
for m in filter(None, A.moves.split(",")):                # the first picture that shows each move landed
    lands.append(next((i for i, s in enumerate(src_t) if s >= float(m) - 1e-6), len(src_t) - 1))
DATA = json.dumps(dict(views=[dict(label=l, **sheets(frames_of(d))) for d, l in VIEWS], fps=curves["fps"], lands=lands))
HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ from the video</title>
<style>
body{margin:0;background:#211d2b;color:#f3efe6;font:16px/1.4 system-ui,sans-serif;padding:14px}
h1{font-size:20px;margin:0 0 4px} p{margin:4px 0 12px;color:#cfc8ba;max-width:60em}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 14px;align-items:center}
button{font:inherit;padding:12px 18px;border-radius:10px;border:2px solid #6d6580;background:#2f2a3d;color:#f3efe6}
button.on{background:#e8b84a;border-color:#e8b84a;color:#1b1722;font-weight:700}
.grid{display:grid;gap:10px;grid-template-columns:repeat(2,minmax(0,1fr));max-width:900px}
.cell{background:#2f2a3d;border-radius:12px;padding:8px;text-align:center}
canvas{width:100%;height:auto;display:block;border-radius:8px;background:#3a3350}
#move{font-weight:700;font-size:18px;min-width:9em} input[type=range]{width:100%;max-width:900px}
</style></head><body>
<h1>__TITLE__, made from the video</h1>
<p>The hero doing the whole kata, mapped from the filmed take. The hero is plain white because this is a quick test render. Tap a speed to slow it down, or drag the slider to any moment.</p>
<div class="bar"><button data-s="1" class="on">Normal speed</button><button data-s="0.5">Half speed</button><button data-s="0.25">Quarter speed</button><button id="pause">Pause</button><span id="move"></span></div>
<input type="range" id="seek" min="0" max="1000" value="0">
<div class="grid" id="grid"></div>
<script>
const D=__DATA__;let speed=1,paused=false,clock=0,last=performance.now();const N=D.views[0].n,LEN=N/D.fps+1.5;
const grid=document.getElementById('grid'),move=document.getElementById('move'),seek=document.getElementById('seek');const items=[];
for(const v of D.views){const c=document.createElement('div');c.className='cell';c.innerHTML='<b>'+v.label+'</b>';
 const cv=document.createElement('canvas');cv.width=v.w;cv.height=v.h;c.appendChild(cv);grid.appendChild(c);
 items.push({ctx:cv.getContext('2d'),v,ims:v.src.map(s=>{const im=new Image();im.src=s;return im;})});}
function tick(now){if(!paused)clock+=(now-last)/1000*speed;last=now;const t=clock%LEN;const f=Math.min(N-1,Math.floor(t*D.fps));
 for(const it of items){const v=it.v,k=f%__PER__,im=it.ims[Math.floor(f/__PER__)];it.ctx.clearRect(0,0,v.w,v.h);
  if(im.complete)it.ctx.drawImage(im,(k%__COLS__)*v.w,Math.floor(k/__COLS__)*v.h,v.w,v.h,0,0,v.w,v.h);}
 let m=0;for(const l of D.lands)if(f>=l)m++;move.textContent=D.lands.length?(m?'Move '+m+' of '+D.lands.length:'Ready'):'';
 if(!seek.matches(':active'))seek.value=Math.round(t/LEN*1000);requestAnimationFrame(tick);}
requestAnimationFrame(tick);
seek.oninput=()=>{clock=seek.value/1000*LEN;};
document.querySelectorAll('button[data-s]').forEach(b=>b.onclick=()=>{speed=+b.dataset.s;document.querySelectorAll('button[data-s]').forEach(x=>x.classList.toggle('on',x===b));});
document.getElementById('pause').onclick=e=>{paused=!paused;e.target.textContent=paused?'Play':'Pause';};
</script></body></html>"""
HTML = HTML.replace("__TITLE__", A.title).replace("__DATA__", DATA).replace("__PER__", str(PER)).replace("__COLS__", str(COLS))
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
open(A.out, "w", encoding="utf-8", newline="\n").write(HTML)
print("wrote", A.out, round(len(HTML) / 1e6, 2), "MB")
