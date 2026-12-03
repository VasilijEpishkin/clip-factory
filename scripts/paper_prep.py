"""Prepare archive images for the paper cut-out (collage) Short style.
usage: paper_prep.py up   IN OUT [--scale 4]      Real-ESRGAN x4 (spandrel, GPU), engravings kept crisp
       paper_prep.py cut  IN OUT [--rim 14]       birefnet cut-out + white paper rim (PNG with alpha)
       paper_prep.py depth IN OUT                 Depth Anything V2 Small (Apache-2.0) -> 16-bit PNG, near = white
       paper_prep.py layers IN DEPTH PREFIX --cuts 0.1,0.33 [--box x0,y0,x1,y1]   multiplane split, hidden parts filled by LaMa
       (models/lama/big-lama.pt from github.com/enesmsahin/simple-lama-inpainting releases)
Models: models/realesrgan/RealESRGAN_x4plus.pth, models/rembg (birefnet-general), HF depth-anything/Depth-Anything-V2-Small-hf."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def up(src, dst, scale=4):
    import torch, spandrel
    model = spandrel.ModelLoader().load_from_file(os.path.join(ROOT, "models/realesrgan/RealESRGAN_x4plus.pth")).cuda().eval().half()
    im = np.asarray(Image.open(src).convert("RGB"), dtype=np.float32) / 255
    h, w, _ = im.shape
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    T, P = 384, 16  # tiles with padding: fits a 6 GB card
    for y in range(0, h, T):
        for x in range(0, w, T):
            y0, x0, y1, x1 = max(0, y - P), max(0, x - P), min(h, y + T + P), min(w, x + T + P)
            t = torch.from_numpy(im[y0:y1, x0:x1]).permute(2, 0, 1)[None].cuda().half()
            with torch.no_grad():
                r = model(t)[0].permute(1, 2, 0).float().clamp(0, 1).cpu().numpy()
            oy, ox = (y - y0) * 4, (x - x0) * 4
            th, tw = min(T, h - y) * 4, min(T, w - x) * 4
            out[y * 4:y * 4 + th, x * 4:x * 4 + tw] = r[oy:oy + th, ox:ox + tw]
    img = Image.fromarray((out * 255).round().astype(np.uint8))
    if scale != 4:
        img = img.resize((w * scale, h * scale), Image.LANCZOS)
    img.save(dst)
    return img.size


def cut(src, dst, rim=14):
    os.environ.setdefault("U2NET_HOME", os.path.join(ROOT, "models/rembg"))
    from rembg import remove, new_session
    im = Image.open(src).convert("RGB")
    a = np.asarray(remove(im, session=new_session("birefnet-general"), only_mask=True)).astype(np.float32) / 255
    a = (a > 0.5).astype(np.uint8) * 255
    # paper rim: grow the mask, fill the ring with off-white, keep a soft outer edge
    grown = Image.fromarray(a).filter(ImageFilter.MaxFilter(rim * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    rgba = Image.new("RGBA", im.size, (244, 238, 224, 0))
    rgba.putalpha(grown)
    obj = im.convert("RGBA"); obj.putalpha(Image.fromarray(a))
    rgba.alpha_composite(obj)
    bbox = rgba.getbbox()
    rgba.crop(bbox).save(dst)
    return bbox


def depth(src, dst):
    from transformers import pipeline
    p = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
    d = np.asarray(p(Image.open(src).convert("RGB"))["predicted_depth"].squeeze().cpu().numpy(), np.float32)
    d = (d - d.min()) / max(1e-6, d.max() - d.min())
    w, h = Image.open(src).size
    Image.fromarray((d * 65535).astype(np.uint16)).resize((w, h), Image.BICUBIC).save(dst)


def fill(img, mask):
    """LaMa (big-lama torchscript, Apache-2.0) fills mask>0 in an RGB uint8 array; runs at <=1600 px, pastes back only the hole."""
    import torch
    m = torch.jit.load(os.path.join(ROOT, "models/lama/big-lama.pt"), map_location="cuda").eval()
    h, w = mask.shape; s = min(1.0, 1600 / max(h, w)); sw, sh = int(w * s) // 8 * 8, int(h * s) // 8 * 8
    im = np.asarray(Image.fromarray(img).resize((sw, sh), Image.LANCZOS), np.float32) / 255
    mk = (np.asarray(Image.fromarray((mask > 0).astype(np.uint8) * 255).resize((sw, sh))) > 0).astype(np.float32)
    with torch.no_grad():
        r = m(torch.from_numpy(im).permute(2, 0, 1)[None].cuda(), torch.from_numpy(mk)[None, None].cuda())[0]
    r = (r.permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255).astype(np.uint8)
    r = np.asarray(Image.fromarray(r).resize((w, h), Image.LANCZOS))
    out = img.copy(); out[mask > 0] = r[mask > 0]
    return out


def layers(src, dpath, prefix, cuts, box=None):
    """Multiplane split by depth (near = white): layer k holds depth band >= cuts[k-1]; whatever nearer bands hide in it
    is filled by LaMa, so layers can slide apart without holes. Writes <prefix>_L0.jpg (opaque) and _L1.._Ln.png (alpha)."""
    im = Image.open(src).convert("RGB"); d = Image.open(dpath)
    if box: im, d = im.crop(box), d.crop(box)
    img = np.asarray(im); D = np.asarray(d, np.float32) / 65535
    grow = lambda m, r: np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(r))) > 0
    for k in range(len(cuts) + 1):
        lo = cuts[k - 1] if k else -1
        hide = grow(D >= cuts[k], 31) if k < len(cuts) else np.zeros_like(D, bool)  # nearer bands, grown to cover halos
        lay = fill(img, hide) if hide.any() else img
        if k == 0:
            Image.fromarray(lay).save(f"{prefix}_L0.jpg", quality=93); continue
        a = Image.fromarray(((D >= lo) | hide).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(1.5))
        out = Image.fromarray(lay).convert("RGBA"); out.putalpha(a); out.save(f"{prefix}_L{k}.png")
    return img.shape[1], img.shape[0]


if __name__ == "__main__":
    cmd, src, dst = sys.argv[1:4]
    opt = lambda k, v: type(v)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else v
    print({"up": lambda: up(src, dst, opt("--scale", 4)), "cut": lambda: cut(src, dst, opt("--rim", 14)), "depth": lambda: depth(src, dst),
           "layers": lambda: layers(src, dst, sys.argv[4], [float(c) for c in opt("--cuts", "0.5").split(",")],
                                    tuple(int(v) for v in opt("--box", "").split(",")) if "--box" in sys.argv else None)}[cmd]())
