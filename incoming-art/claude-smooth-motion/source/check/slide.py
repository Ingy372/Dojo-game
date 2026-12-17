import json, sys, numpy as np
C = json.load(open(sys.argv[1])); fr = C["frames"]
for s in "LR":
    P = np.array([f["foot" + s][:3] for f in fr]); d = np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1); g = (P[1:, 2] < 0.075) & (P[:-1, 2] < 0.075)
    sl = d * g; w = np.convolve(sl, np.ones(20), mode="same"); i = 0; out = []
    while i < len(w):
        if w[i] > 0.25:
            j = i
            while j < len(w) and w[j] > 0.25: j += 1
            out.append((i, j, round(float(sl[i:j].sum()), 2))); i = j
        i += 1
    print(s, "slide on the floor %.2f m;" % sl.sum(), out)
print(C["beats"])
