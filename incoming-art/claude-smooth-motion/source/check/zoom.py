import json, sys, numpy as np, cv2
from PIL import Image, ImageDraw
track, video, out = sys.argv[1], sys.argv[2], sys.argv[3]; times = [float(x) for x in sys.argv[4:]]
d = json.load(open(track)); fr = [f for f in d["frames"] if f["ok"]]; T = np.array([f["t"] for f in fr]); I = np.array([f["img"] for f in fr])[:, :, :2]
cap = cv2.VideoCapture(video); cells = []
for t in times:
    i = int(np.argmin(np.abs(T - t))); cap.set(cv2.CAP_PROP_POS_MSEC, T[i] * 1000); ok, im = cap.read()
    H, W = im.shape[:2]; x0, y0, x1, y1 = I[i, :, 0].min() * W, I[i, :, 1].min() * H, I[i, :, 0].max() * W, I[i, :, 1].max() * H
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hh = max(0.12 * H, (y1 - y0) * 0.58); hw = hh * 0.8
    a, b = int(max(0, cx - hw)), int(max(0, cy - hh)); crop = im[b:int(min(H, cy + hh)), a:int(min(W, cx + hw))]
    p = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).resize((320, 400)); dr = ImageDraw.Draw(p); dr.rectangle((0, 0, 44, 13), fill=(0, 0, 0)); dr.text((2, 1), "%.2f" % T[i], fill=(255, 255, 0)); cells.append(p)
cols = 6; S = Image.new("RGB", (320 * cols, 400 * ((len(cells) + cols - 1) // cols)), (255, 255, 255))
for k, c in enumerate(cells): S.paste(c, ((k % cols) * 320, (k // cols) * 400))
S.save(out, quality=80)
