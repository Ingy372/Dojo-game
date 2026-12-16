"""Makes a plain video of a kata's test pictures (front and corner side by side, with a move counter), for watching on
a phone where the review page will not open. Two steps:

    python make_kata_video.py frames --stills <dir> --curves <dump> --anim smooth_kata_bf1 --title "Basic Form 1" --moves 6.02,... --work <dir>
    blender -b -P make_kata_video.py -- encode --work <dir> --out <file.mp4> --fps 30

The second step uses Blender's built-in video writer (H.264, plays on iPhone and Android), so nothing extra is installed.
"""
import sys, os, argparse
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("step"); ap.add_argument("--stills"); ap.add_argument("--curves"); ap.add_argument("--anim"); ap.add_argument("--title", default="")
ap.add_argument("--moves", default=""); ap.add_argument("--work", required=True); ap.add_argument("--out"); ap.add_argument("--fps", type=int, default=30)
A = ap.parse_args(argv)
if A.step == "frames":
    import cv2, json, re, numpy as np
    os.makedirs(A.work, exist_ok=True)
    src_t = [r["src_t"] for r in json.load(open(A.curves))["frames"]]
    lands = [next((i for i, s in enumerate(src_t) if s >= float(m) - 1e-6), len(src_t) - 1) for m in filter(None, A.moves.split(","))]
    def frames_of(d):
        fs = [f for f in os.listdir(A.stills) if f.startswith(A.anim + "__" + d + "__")]
        return sorted(fs, key=lambda f: int(re.findall(r"__(\d+)\.png", f)[0]))
    S, SW = frames_of("S"), frames_of("SW"); BG = np.array([80, 51, 58], np.float32)      # the page's purple, as blue-green-red
    FJ = os.path.join(A.stills, "follow.json"); FOL = json.load(open(FJ)) if os.path.exists(FJ) else None
    def floor(shape, i, d):
        """The floor the hero walks over, as half-metre squares, when the camera follows him (so the footwork shows)."""
        h, w = shape[:2]; bg = np.empty((h, w, 3), np.float32); bg[:] = BG
        if FOL is None:
            return bg
        fx, fy = FOL["follow"][min(i, len(FOL["follow"]) - 1)]; th = np.radians(FOL["dirs"][d]); ppm = w / FOL["ortho"]; cp = np.cos(np.radians(FOL["pitch"]))
        def pt(gx, gy):
            lx, ly = gx - fx, -(gy - fy); wx, wy = lx * np.cos(th) - ly * np.sin(th), lx * np.sin(th) + ly * np.cos(th)
            return (int(round(w / 2 + wx * ppm)), int(round(h * FOL["anchor"] - wy * cp * ppm)))
        for g in np.arange(-6, 6.01, 0.5):
            col = (112, 84, 92) if abs(g) > 1e-6 else (150, 120, 130)
            cv2.line(bg, pt(g, -6), pt(g, 6), col, 2 if abs(g) < 1e-6 else 1, cv2.LINE_AA); cv2.line(bg, pt(-6, g), pt(6, g), col, 2 if abs(g) < 1e-6 else 1, cv2.LINE_AA)
        cv2.circle(bg, pt(0, 0), 7, (74, 184, 232), 2, cv2.LINE_AA)     # where the kata starts
        return bg
    for i, (a, b) in enumerate(zip(S, SW)):
        tiles = []
        for f, label, d in ((a, "From the front", "S"), (b, "From the corner", "SW")):
            im = cv2.imread(os.path.join(A.stills, f), cv2.IMREAD_UNCHANGED).astype(np.float32); al = im[:, :, 3:] / 255.0
            rgb = (im[:, :, :3] * al + floor(im.shape, i, d) * (1 - al)).astype(np.uint8); rgb = cv2.resize(rgb, (480, 600), interpolation=cv2.INTER_AREA)
            cv2.putText(rgb, label, (12, 588), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (199, 177, 185), 1, cv2.LINE_AA); tiles.append(rgb)
        pic = np.hstack(tiles); bar = np.full((60, pic.shape[1], 3), (43, 29, 33), np.uint8)
        m = sum(1 for l in lands if i >= l)
        cv2.putText(bar, A.title, (12, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (230, 239, 243), 2, cv2.LINE_AA)
        cv2.putText(bar, ("Move %d of %d" % (m, len(lands))) if m else "Ready", (700, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (74, 184, 232), 2, cv2.LINE_AA)
        cv2.imwrite(os.path.join(A.work, "f%04d.png" % (i + 1)), np.vstack([bar, pic]))
    print("frames", len(S))
else:
    import bpy
    fs = sorted(f for f in os.listdir(A.work) if f.startswith("f") and f.endswith(".png"))
    sc = bpy.context.scene; se = sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
    st = strips.new_image("kata", os.path.join(A.work, fs[0]), 1, 1)
    for f in fs[1:]:
        st.elements.append(f)
    sc.frame_start = 1; sc.frame_end = len(fs); r = sc.render; r.resolution_x = 960; r.resolution_y = 660; r.resolution_percentage = 100
    r.fps = A.fps; r.fps_base = 1.0
    try:
        r.image_settings.media_type = "VIDEO"
    except Exception:
        pass
    r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "MEDIUM"; r.ffmpeg.gopsize = 30; r.ffmpeg.audio_codec = "NONE"
    sc.view_settings.view_transform = "Standard"; r.filepath = A.out
    bpy.ops.render.render(animation=True)
    print("wrote", A.out)
