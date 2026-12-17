"""Film strip of a tracked video: a cropped frame every --step seconds with its time, in pages."""
import json, sys, numpy as np, cv2
from PIL import Image, ImageDraw
track, video, t0, t1, step, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
d = json.load(open(track)); fr = [f for f in d["frames"] if f["ok"]]; T = np.array([f["t"] for f in fr]); I = np.array([f["img"] for f in fr])[:, :, :2]
cap = cv2.VideoCapture(video); cells = []
for t in np.arange(t0, t1 + 1e-6, step):
    i = int(np.argmin(np.abs(T - t))); cap.set(cv2.CAP_PROP_POS_MSEC, T[i] * 1000); ok, im = cap.read()
    if not ok: continue
    H, W = im.shape[:2]; x0, y0, x1, y1 = I[i, :, 0].min() * W, I[i, :, 1].min() * H, I[i, :, 0].max() * W, I[i, :, 1].max() * H
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hh = max(0.13 * H, (y1 - y0) * 0.62); hw = hh * 0.8
    a, b = int(max(0, cx - hw)), int(max(0, cy - hh)); crop = im[b:int(min(H, cy + hh)), a:int(min(W, cx + hw))]
    p = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).resize((160, 200)); dr = ImageDraw.Draw(p); dr.rectangle((0, 0, 40, 13), fill=(0, 0, 0)); dr.text((2, 1), "%.1f" % T[i], fill=(255, 255, 0)); cells.append(p)
cols, rows = 12, 5; per = cols * rows
for pg in range(0, len(cells), per):
    part = cells[pg:pg + per]; S = Image.new("RGB", (160 * cols, 200 * ((len(part) + cols - 1) // cols)), (255, 255, 255))
    for k, c in enumerate(part): S.paste(c, ((k % cols) * 160, (k // cols) * 200))
    S.save("%s_%d.jpg" % (out, pg // per), quality=78)
print(len(cells), "frames", (len(cells) + per - 1) // per, "pages")
