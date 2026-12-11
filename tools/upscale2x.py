"""
2x super-resolution for the photographic layers, so they stay sharp when shown larger than the poster pixels
(wide screens, high-density displays). Uses OpenCV's dnn_superres with an EDSR x2 model when one is given,
otherwise falls back to Lanczos + a light unsharp mask.

    from upscale2x import upscale2x; big = upscale2x(rgb_uint8, model="/path/EDSR_x2.pb")

Model: EDSR_x2.pb from github.com/Saafke/EDSR_Tensorflow (not committed: 38 MB). Needs opencv-contrib-python.
EDSR takes a few minutes per layer on a CPU; set SR_CACHE=<folder> to reuse earlier results while iterating.
"""
import hashlib
import os
from pathlib import Path

import numpy as np


def upscale2x(rgb, model=None, tile=192, pad=12):
    if not model:
        from PIL import Image, ImageFilter
        h, w, _ = rgb.shape
        im = Image.fromarray(rgb).resize((w * 2, h * 2), Image.LANCZOS)
        return np.asarray(im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2)))
    cache = os.environ.get("SR_CACHE")
    key = None
    if cache:
        key = Path(cache) / (hashlib.sha1(rgb.tobytes() + str(rgb.shape).encode()).hexdigest() + ".npy")
        if key.exists():
            return np.load(key)
    out = _edsr(rgb, model, tile, pad)
    if key is not None:
        key.parent.mkdir(parents=True, exist_ok=True)
        np.save(key, out)
    return out


def _edsr(rgb, model, tile, pad):
    """Runs EDSR in overlapping tiles (keeps memory flat) and stitches the centres."""
    import cv2
    h, w, _ = rgb.shape
    sr = cv2.dnn_superres.DnnSuperResImpl_create()
    sr.readModel(model)
    sr.setModel("edsr", 2)
    bgr = rgb[..., ::-1].copy()
    out = np.zeros((h * 2, w * 2, 3), np.uint8)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            y0, x0 = max(0, y - pad), max(0, x - pad)
            y1, x1 = min(h, y + tile + pad), min(w, x + tile + pad)
            up = sr.upsample(bgr[y0:y1, x0:x1])
            ty, tx = (y - y0) * 2, (x - x0) * 2
            th, tw = min(tile, h - y) * 2, min(tile, w - x) * 2
            out[y * 2:y * 2 + th, x * 2:x * 2 + tw] = up[ty:ty + th, tx:tx + tw]
    return out[..., ::-1].copy()
