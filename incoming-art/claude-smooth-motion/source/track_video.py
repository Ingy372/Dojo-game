"""Follows a person's joints in a video with MediaPipe Pose (runs on this PC only) and saves them as JSON.
   python track_video.py <video> <out.json> <start s> <end s> [check-sheet.jpg]
The video itself is never copied into the repository."""
import sys, json, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
src, out, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
sheet = sys.argv[5] if len(sys.argv) > 5 else None
MODEL = r"C:/Users/Muth3/dojo-mocap-venv/models/pose_landmarker_heavy.task"
opt = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO,
                                   num_poses=1, min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
lm = vision.PoseLandmarker.create_from_options(opt)
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
frames, tiles = [], []
last_ts = -1
CONN = [(11,12),(11,13),(13,15),(12,14),(14,16),(11,23),(12,24),(23,24),(23,25),(25,27),(24,26),(26,28),(27,31),(28,32),(27,29),(28,30)]
while True:
    t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
    ok, f = cap.read()
    if not ok or t > t1: break
    rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    last_ts = max(last_ts + 1, int(t * 1000))      # phone videos can repeat a time stamp
    r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), last_ts)
    if not r.pose_world_landmarks:
        frames.append({"t": t, "ok": False}); continue
    w = r.pose_world_landmarks[0]; im = r.pose_landmarks[0]
    frames.append({"t": t, "ok": True, "world": [[p.x, p.y, p.z, p.visibility] for p in w], "img": [[p.x, p.y, p.z] for p in im]})
    if sheet and len(frames) % 6 == 1:
        h, wd = f.shape[:2]
        for a, b in CONN:
            col = (0, 255, 0) if (a % 2 == 1) else (0, 128, 255)      # green = the person's left, orange = right
            cv2.line(f, (int(im[a].x * wd), int(im[a].y * h)), (int(im[b].x * wd), int(im[b].y * h)), col, 8)
        f = cv2.resize(f, (216, 384)); cv2.putText(f, "%.1f" % t, (4, 20), 0, 0.6, (0, 255, 255), 2); tiles.append(f)
json.dump({"fps": fps, "size": [cap.get(3), cap.get(4)], "frames": frames}, open(out, "w"))
print("tracked", len(frames), "frames;", sum(1 for x in frames if not x["ok"]), "missed; fps", fps)
if sheet and tiles:
    cols = 9; rows = []
    for i in range(0, len(tiles), cols):
        row = tiles[i:i + cols]; row += [np.zeros_like(tiles[0])] * (cols - len(row)); rows.append(np.hstack(row))
    cv2.imwrite(sheet, np.vstack(rows))
