#!/usr/bin/env python3
"""
Cuts the text-free areas (leaves, steam, bowl, spice bowl) out of the approved holding-page posters in design/reference/
and writes feathered WebP layers to src/assets/art/. Also builds the logo emblem, favicons and social-share image.

The posters are flattened (text baked in), so these crops are the only photography available. When the original
text-free photography is supplied, drop it into src/assets/art/ under the same file names and the page picks it up.

    SR_MODEL=/path/EDSR_x2.pb python3 tools/extract_assets.py    (needs Pillow, numpy, opencv-contrib-python)

Without SR_MODEL the 2x layers fall back to Lanczos + unsharp mask (softer).
"""
import os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
REF, ART, PUB = ROOT / "design/reference", ROOT / "src/assets/art", ROOT / "public"
LOGO_SRC = ROOT / "tools/logo-source.png"
ART.mkdir(parents=True, exist_ok=True); PUB.mkdir(exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent)); from upscale2x import upscale2x  # noqa: E402

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

SR_MODEL = os.environ.get("SR_MODEL")  # optional EDSR_x2.pb for the 2x bowl layers, see tools/upscale2x.py


def layer(src, box, name, feather, erase=(), quality=88, soft=46, erase_poly=None, poly_blur=5, inpaint=(), scale=1,
          keep=()):
    """Crop `box` from a poster and save it as a WebP layer with alpha.
    feather: edges to fade (left/right/top/bottom -> poster px). All other coordinates are poster px:
    erase: rects made transparent (soft on their right/bottom edge); erase_poly: polygon made transparent;
    inpaint: ("gold" | "bright", (x0, y0, x1, y1)) areas whose gold strokes / bright text are painted out of the photo
    (the live page draws its own). keep: (polygon, blur px) areas forced fully opaque after feathering, so a wide
    feather can blend the backdrop into the page without fading the subject (the bowl's rim).
    scale=2 stores the layer at twice the poster resolution (super-resolution)."""
    rgb = np.array(src.crop(box).convert("RGB")); h, w = rgb.shape[:2]
    if inpaint:
        import cv2
        mask = np.zeros((h, w), np.uint8); r, g, b = (rgb[..., i].astype(int) for i in range(3))
        lum = (r + g + b) / 3
        hit = {"gold": (r > 45) & (r - b > 25), "bright": lum > 22,
               "text": (lum > 90) | ((r > 80) & (r - b > 45))}  # cream/gold lettering, but not the dimmer steam
        for kind, (x0, y0, x1, y1) in inpaint:
            sl = (slice(max(0, y0 - box[1]), y1 - box[1]), slice(max(0, x0 - box[0]), x1 - box[0]))
            mask[sl] = np.where(hit[kind][sl], 255, mask[sl])
        mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
        rgb = cv2.inpaint(rgb, mask, 5, cv2.INPAINT_TELEA)
        # inpainting large letters leaves faint smears; the backdrop there is plain, so smooth the patched areas out
        soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 3)[..., None]
        rgb = (rgb * (1 - soft) + cv2.GaussianBlur(rgb, (0, 0), 7) * soft).astype(np.uint8)
    k = scale
    if k == 2:
        rgb = upscale2x(rgb, SR_MODEL)
    h, w = rgb.shape[:2]
    a = np.ones((h, w), np.float32)
    xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
    if "left" in feather: a = a * smooth(xs / (feather["left"] * k))
    if "right" in feather: a = a * smooth((w - 1 - xs) / (feather["right"] * k))
    if "top" in feather: a = a * smooth(ys / (feather["top"] * k))
    if "bottom" in feather: a = a * smooth((h - 1 - ys) / (feather["bottom"] * k))
    for (x0, y0, x1, y1) in erase:  # erased rect, soft on its right/bottom edges so no hard seam shows on the page
        wx = smooth(((x1 - box[0]) * k - xs) / (soft * k)); wy = smooth(((y1 - box[1]) * k - ys) / (soft * k))
        a = a * (1 - wx * wy)
    if erase_poly:
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([((x - box[0]) * k, (y - box[1]) * k) for x, y in erase_poly], fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(poly_blur * k)), np.float32) / 255
        a = a * (1 - m)
    for poly, blur in keep:
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([((x - box[0]) * k, (y - box[1]) * k) for x, y in poly], fill=255)
        a = np.maximum(a, np.asarray(m.filter(ImageFilter.GaussianBlur(blur * k)), np.float32) / 255)
    arr = np.dstack([rgb, (a * 255).astype(np.uint8)])
    out = ART / f"{name}.webp"; Image.fromarray(arr, "RGBA").save(out, "WEBP", quality=quality, method=6)
    print(f"{name:12} {w}x{h}  {out.stat().st_size//1024} KB")

D = Image.open(REF / "holding-desktop.png"); M = Image.open(REF / "holding-mobile.jpg")
# desktop poster 1672 x 941
layer(D, (0, 0, 420, 520),      "d-leaves", dict(right=120, bottom=140))
# bowl + steam. Starts left of the bowl so its whole outer rim is kept; the poster's lettering and notice-box frame in
# that strip are painted out. Stored at 2x because the bowl is shown larger on wide screens.
# outer edge of the bowl (traced from the poster, 3 px outside the rim) and the cloth below it stay fully opaque, so the
# backdrop around them can fade into the page over a wide band without a visible edge on 16:10 or wider screens
BOWL_RIM_LEFT = [(1215, 538), (1180, 556), (1158, 567), (1144, 577), (1129, 587), (1118, 597), (1108, 607), (1101, 617),
                 (1093, 627), (1089, 637), (1085, 647), (1083, 657), (1081, 667), (1083, 677), (1083, 687), (1086, 697),
                 (1090, 707), (1094, 717), (1101, 737), (1110, 747), (1117, 757), (1126, 767), (1137, 777),
                 (1149, 787), (1159, 797), (1169, 807), (1190, 820), (1672, 820), (1672, 538)]
BELOW_BOWL = [(1086, 812), (1672, 812), (1672, 941), (1086, 941)]
layer(D, (1052, 0, 1672, 941),  "d-right",  dict(left=160, top=70), scale=2, quality=86,
      keep=[(BOWL_RIM_LEFT, 1.2), (BELOW_BOWL, 12)],
      inpaint=[("gold", (1052, 290, 1092, 310)),     # right-hand rule beside SOMETHING
               ("bright", (1052, 505, 1112, 585)),   # "...LE." of UNFORGETTABLE and its full stop
               ("bright", (1052, 425, 1072, 510)),   # rays beside RICH
               ("bright", (1052, 600, 1064, 664)),
               ("gold", (1052, 664, 1080, 782)),     # notice-box side and corners
               ("gold", (1052, 714, 1089, 730))])    # notice-box tick
# spice bowl, bottom-left: its outline (traced from the poster, 2 px outside the rim) stays fully opaque so the rim is
# not caught by the cloth strip's top fade
SPICE_BOWL_D = [(0, 838), (16, 835), (32, 832), (48, 830), (64, 829), (80, 829), (96, 831), (112, 833), (128, 836),
                (136, 840), (144, 842), (152, 846), (160, 852), (168, 859), (176, 869), (179, 877), (180, 885),
                (181, 893), (180, 901), (179, 909), (177, 917), (176, 925), (173, 933), (172, 941), (0, 941)]
layer(D, (0, 818, 1112, 941),   "d-floor",  dict(top=50, right=170), scale=2, quality=86, keep=[(SPICE_BOWL_D, 1)])
# seamless strip of the green cloth (mirrored copy appended), tiled sideways on screens wider than the design
_c = D.crop((620, 818, 1090, 941)).convert("RGB"); _t = Image.new("RGB", (940, _c.height))
_t.paste(_c, (0, 0)); _t.paste(_c.transpose(Image.FLIP_LEFT_RIGHT), (470, 0))
_a = np.ones((_t.height, 940), np.float32) * smooth(np.arange(_t.height, dtype=np.float32)[:, None] / 50)
_arr = np.dstack([np.array(_t), (_a * 255).astype(np.uint8)]); Image.fromarray(_arr, "RGBA").save(ART / "d-cloth.webp", "WEBP", quality=88, method=6); print("d-cloth      940x123")
# mobile poster 900 x 1600
layer(M, (0, 0, 250, 455),      "m-leaves", dict(right=70, bottom=90))
layer(M, (0, 462, 140, 1050),   "m-trunk",  dict(right=60, top=40, bottom=120))
# steam rising on the right; the lettering and rules that cross it in the poster are painted out
layer(M, (690, 100, 900, 1090), "m-steam",  dict(left=90, top=60, bottom=120),
      inpaint=[("text", (690, 440, 790, 870)), ("text", (690, 960, 740, 1075))])
# bowl. The notice box overlaps the top of this crop: everything above the rim (traced from the poster, 4 px outside
# the rim's outer edge so the rim itself is kept whole) is cut away; frame strokes over the rim are painted out.
BOWL_ABOVE_RIM = [(318, 1000), (900, 1000), (900, 1044), (880, 1045), (840, 1041), (800, 1044), (760, 1047),
                  (720, 1052), (700, 1055), (680, 1059), (660, 1063), (640, 1067), (620, 1071), (600, 1076),
                  (580, 1083), (540, 1096), (493, 1116), (451, 1136), (424, 1155), (399, 1175), (381, 1195),
                  (366, 1215), (357, 1235), (347, 1255), (346, 1270), (318, 1270)]
layer(M, (318, 1000, 900, 1600),"m-bowl",   dict(left=24, top=40), erase_poly=BOWL_ABOVE_RIM, poly_blur=1.5, scale=2,
      quality=84, inpaint=[("gold", (630, 1062, 728, 1074)), ("bright", (318, 1100, 344, 1420))])
SPICE_BOWL_M = [(0, 1425), (12, 1422), (24, 1420), (42, 1419), (60, 1420), (78, 1420), (84, 1424), (90, 1426),
                (96, 1429), (102, 1432), (108, 1434), (114, 1440), (120, 1446), (126, 1453), (132, 1464), (135, 1475),
                (136, 1486), (132, 1500), (129, 1520), (124, 1540), (118, 1600), (0, 1600)]
layer(M, (0, 1408, 460, 1600),  "m-corner", dict(top=36, right=90), scale=2, quality=86, keep=[(SPICE_BOWL_M, 1)])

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
