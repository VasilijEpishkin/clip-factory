# Clean alpha matting for cut-outs on a flat grey studio background: rembg mask -> trimap -> PyMatting alpha + foreground decontamination.
import sys, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
from pymatting import estimate_alpha_cf, estimate_foreground_ml

def matte(rgb: Image.Image, sess) -> Image.Image:
    img = np.asarray(rgb.convert('RGB')).astype(np.float64) / 255
    a0 = np.asarray(remove(rgb, session=sess, only_mask=True)).astype(np.float64) / 255
    fg = (a0 > 0.95).astype(np.uint8); bg = (a0 < 0.05).astype(np.uint8)
    fg = cv2.erode(fg, np.ones((7, 7), np.uint8)); bg = cv2.erode(bg, np.ones((9, 9), np.uint8))
    tri = np.full(a0.shape, 0.5); tri[fg == 1] = 1; tri[bg == 1] = 0
    alpha = estimate_alpha_cf(img, tri)
    F = estimate_foreground_ml(img, alpha)
    out = np.dstack([np.clip(F, 0, 1), np.clip(alpha, 0, 1)])
    return Image.fromarray((out * 255).astype(np.uint8), 'RGBA')

def degrey(orig: Image.Image, matted: Image.Image, band=30) -> Image.Image:
    # Removes the studio grey trapped between hair curls: near the outline, pixels close to the bg colour lose alpha, the rest are unmixed from bg.
    o = np.asarray(orig.convert('RGB')).astype(np.float32); m = np.asarray(matted).astype(np.float32); a = m[..., 3] / 255
    bg = np.median(o[a < 0.02], axis=0); d = np.linalg.norm(o - bg, axis=2)
    dist = cv2.distanceTransform((a >= 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    a2 = cv2.GaussianBlur(np.where(dist < band, np.minimum(a, np.clip((d - 10) / 35, 0, 1)), a), (0, 0), 0.6)
    ae = np.maximum(a2, 0.08)[..., None]
    F = np.where((a2 > 0.97)[..., None], m[..., :3], np.clip((o - (1 - ae) * bg) / ae, 0, 255))
    return Image.fromarray(np.dstack([F, np.clip(a2, 0, 1) * 255]).astype(np.uint8), 'RGBA')

if __name__ == '__main__':
    sess = new_session('isnet-general-use')
    src, dst = sys.argv[1], sys.argv[2]
    matte(Image.open(src), sess).save(dst); print('ok', dst)
