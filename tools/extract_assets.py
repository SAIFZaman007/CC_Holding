#!/usr/bin/env python3
"""
Cuts the text-free areas (leaves, steam, bowl, spice bowl) out of the approved holding-page posters in design/reference/
and writes feathered WebP layers to src/assets/art/. Also builds the logo emblem, favicons and social-share image.

The posters are flattened (text baked in), so these crops are the only photography available. When the original
text-free photography is supplied, drop it into src/assets/art/ under the same file names and the page picks it up.

    python3 tools/extract_assets.py        (needs Pillow and numpy)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
REF, ART, PUB = ROOT / "design/reference", ROOT / "src/assets/art", ROOT / "public"
LOGO_SRC = ROOT / "tools/logo-source.png"
ART.mkdir(parents=True, exist_ok=True); PUB.mkdir(exist_ok=True)

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def layer(src, box, name, feather, erase=(), quality=88, soft=46, erase_poly=None, poly_blur=5, inpaint=()):
    """crop `box`, feather the listed edges (left/right/top/bottom -> px), erase rects (in source px) and save as WebP+alpha"""
    im = src.crop(box).convert("RGBA"); w, h = im.size
    if inpaint:  # (x0, y0, x1, y1) boxes in crop coords: remove thin bright gold strokes (poster frame remnants)
        import cv2
        rgb = np.array(im.convert("RGB")); mask = np.zeros((h, w), np.uint8)
        for (x0, y0, x1, y1) in inpaint:
            r, g, b = (rgb[y0:y1, x0:x1, i].astype(int) for i in range(3))
            mask[y0:y1, x0:x1] = ((r > 120) & (r - b > 60) & (g > 80)).astype(np.uint8) * 255
        mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        out = cv2.inpaint(rgb, mask, 4, cv2.INPAINT_TELEA)
        im = Image.fromarray(out).convert("RGBA")
    a = np.ones((h, w), np.float32)
    xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
    if "left" in feather: a = a * smooth(xs / feather["left"])
    if "right" in feather: a = a * smooth((w - 1 - xs) / feather["right"])
    if "top" in feather: a = a * smooth(ys / feather["top"])
    if "bottom" in feather: a = a * smooth((h - 1 - ys) / feather["bottom"])
    for (x0, y0, x1, y1) in erase:  # erased rect, soft on its right/bottom edges so no hard seam shows on the page
        wx = smooth((x1 - box[0] - xs) / soft); wy = smooth((y1 - box[1] - ys) / soft)
        a = a * (1 - wx * wy)
    if erase_poly:  # polygon in crop coordinates, blurred edge
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon(erase_poly, fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(poly_blur)), np.float32) / 255
        a = a * (1 - m)
    arr = np.array(im); arr[..., 3] = (a * 255).astype(np.uint8)
    out = ART / f"{name}.webp"; Image.fromarray(arr, "RGBA").save(out, "WEBP", quality=quality, method=6)
    print(f"{name:12} {w}x{h}  {out.stat().st_size//1024} KB")

D = Image.open(REF / "holding-desktop.png"); M = Image.open(REF / "holding-mobile.jpg")
# desktop poster 1672 x 941
layer(D, (0, 0, 420, 520),      "d-leaves", dict(right=120, bottom=140))
layer(D, (1092, 0, 1672, 941),  "d-right",  dict(left=26, top=70), erase=[(1000, 0, 1118, 600)], soft=22)
layer(D, (0, 818, 1112, 941),   "d-floor",  dict(top=50, right=170))
# seamless strip of the green cloth (mirrored copy appended), tiled sideways on screens wider than the design
_c = D.crop((620, 818, 1090, 941)).convert("RGB"); _t = Image.new("RGB", (940, _c.height))
_t.paste(_c, (0, 0)); _t.paste(_c.transpose(Image.FLIP_LEFT_RIGHT), (470, 0))
_a = np.ones((_t.height, 940), np.float32) * smooth(np.arange(_t.height, dtype=np.float32)[:, None] / 50)
_arr = np.dstack([np.array(_t), (_a * 255).astype(np.uint8)]); Image.fromarray(_arr, "RGBA").save(ART / "d-cloth.webp", "WEBP", quality=88, method=6); print("d-cloth      940x123")
# mobile poster 900 x 1600
layer(M, (0, 0, 250, 455),      "m-leaves", dict(right=70, bottom=90))
layer(M, (0, 462, 140, 1050),   "m-trunk",  dict(right=60, top=40, bottom=120))
layer(M, (790, 100, 900, 1090), "m-steam",  dict(left=70, top=60, bottom=120))
# the notice box of the poster overlaps the top of this crop: cut away everything above the bowl's rim
BOWL_ABOVE_RIM = [(0, 0), (404, 0), (404, 56), (386, 58), (366, 61), (350, 64), (335, 70), (300, 76), (250, 86), (180, 106), (120, 138), (60, 190), (20, 250), (0, 300)]
layer(M, (335, 1000, 900, 1600),"m-bowl",   dict(left=28, top=40), erase_poly=BOWL_ABOVE_RIM, poly_blur=3,
      inpaint=[(300, 40, 400, 74)])
layer(M, (0, 1408, 460, 1600),  "m-corner", dict(top=36, right=90))

def emblem(src, box, name, scale=2):
    """Logo mark (CC + steam + spoon) as drawn in each poster. The dark backdrop is keyed out by brightness,
    then the layer is upscaled and lightly sharpened so it stays crisp on high-density screens."""
    im = src.crop(box).convert("RGB"); a = np.asarray(im).astype(np.float32)
    alpha = smooth((a.max(axis=2) - 13) / 26)
    rgba = np.dstack([a, alpha * 255]).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA"); bb = out.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox(); out = out.crop(bb)
    out = out.resize((out.width * scale, out.height * scale), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 70, 2))
    out.save(ART / f"{name}.webp", "WEBP", quality=92, method=6); print(f"{name:12} {out.size}")

emblem(M, (300, 100, 590, 352), "emblem-m")
emblem(D, (690, 8, 925, 197), "emblem-d")

# favicons / app icons come from the brand logo already used on the storefront; the wordmark on the page is live text
if LOGO_SRC.exists():
    L = Image.open(LOGO_SRC).convert("RGBA")
    emb = L.crop((140, 0, 650, 520)); bb = emb.getchannel("A").getbbox(); emb = emb.crop(bb)
    # favicons / app icons: emblem centred on the page's dark green
    def icon(px, pad, fn):
        c = Image.new("RGBA", (px, px), (3, 17, 10, 255)); e = emb.copy(); s = (px * (1 - 2 * pad)) / max(e.size)
        e = e.resize((round(e.width * s), round(e.height * s)), Image.LANCZOS)
        c.alpha_composite(e, ((px - e.width) // 2, (px - e.height) // 2)); c.convert("RGB").save(PUB / fn, optimize=True)
    icon(32, .06, "favicon-32.png"); icon(180, .14, "apple-touch-icon.png"); icon(192, .12, "icon-192.png"); icon(512, .12, "icon-512.png")
# social share image: the approved desktop poster, 1200 px wide
D.convert("RGB").resize((1200, round(1200 * D.height / D.width)), Image.LANCZOS).save(PUB / "og-image.jpg", quality=86, optimize=True, progressive=True)
print("done")
