"""Line art -> ordered pen strokes (JSON) for draw-on animation.
usage: trace_lines.py in.png out.json [--bright] [--order y|x|len] [--min 12]
Skeletonizes the ink, walks each skeleton component into polylines, simplifies them."""
import sys, json, numpy as np, cv2
from skimage.morphology import skeletonize
a = sys.argv; src, dst = a[1], a[2]
bright = '--bright' in a; order = a[a.index('--order') + 1] if '--order' in a else 'y'
mn = int(a[a.index('--min') + 1]) if '--min' in a else 12
g = cv2.imread(src, cv2.IMREAD_GRAYSCALE); h, w = g.shape
ink = (g > 150) if bright else (g < 150)
sk = skeletonize(ink)
pts = set(zip(*np.nonzero(sk)))
nb = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
deg = lambda p: sum((p[0]+dy, p[1]+dx) in pts for dy, dx in nb)
paths = []
while pts:
    start = min((p for p in pts if deg(p) == 1), default=None, key=lambda p: (p[0]//40, p[1])) or min(pts)
    line = [start]; pts.discard(start); cur = start
    while True:
        nxt = [(cur[0]+dy, cur[1]+dx) for dy, dx in nb if (cur[0]+dy, cur[1]+dx) in pts]
        if not nxt: break
        cur = nxt[0]; pts.discard(cur); line.append(cur)
    if len(line) >= mn:
        c = np.array([[p[1], p[0]] for p in line], np.int32).reshape(-1, 1, 2)
        s = cv2.approxPolyDP(c, 0.8, False).reshape(-1, 2).tolist()
        paths.append(s)
key = {'y': lambda p: (min(q[1] for q in p)//60, min(q[0] for q in p)), 'x': lambda p: min(q[0] for q in p), 'len': lambda p: -len(p)}[order]
paths.sort(key=key)
json.dump({'w': w, 'h': h, 'paths': paths}, open(dst, 'w'))
print(dst, len(paths), 'strokes')
