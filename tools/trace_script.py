"""
Traces the gold lettering of the poster's "It's almost here!" line (and its brush underline) into SVG outlines.
The lettering is hand-drawn brush script, so a font cannot match it; vector outlines can, and stay sharp at any size.
Output goes to src/components/scriptPaths.ts (see the bottom of this file). Needs: pip install potracer pillow numpy

    python3 tools/trace_script.py <poster> x0 y0 x1 y1 <out-prefix> 6
"""
import numpy as np, potrace, sys
from PIL import Image, ImageFilter
src, box, out, k = sys.argv[1], tuple(map(int,sys.argv[2:6])), sys.argv[6], int(sys.argv[7])
im = Image.open(src).convert('RGB').crop(box)
a = np.asarray(im).astype(float)
r,g,b = a[...,0],a[...,1],a[...,2]
lum = 0.5*r+0.4*g+0.1*b
gold = np.clip((r-b-18)/60,0,1)                # warm / gold only, rejects grey smoke
score = np.clip((lum-45)/90,0,1)*gold
sc = Image.fromarray((score*255).astype(np.uint8)).resize((im.width*k,im.height*k),Image.BICUBIC).filter(ImageFilter.GaussianBlur(k*0.45))
m = np.asarray(sc)>92
Image.fromarray((m*255).astype(np.uint8)).save(out+'_mask.png')
bm = potrace.Bitmap(~m)
pl = bm.trace(turdsize=int(k*k*2.5), turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY, alphamax=1.15, opticurve=True, opttolerance=0.6)
parts=[]
f=lambda p: f"{p.x/k:.1f} {p.y/k:.1f}"
for c in pl:
    d=f"M{f(c.start_point)}"
    for s in c.segments:
        if s.is_corner: d+=f"L{f(s.c)}L{f(s.end_point)}"
        else: d+=f"C{f(s.c1)} {f(s.c2)} {f(s.end_point)}"
    parts.append(d+"Z")
path="".join(parts)
open(out+'.path','w').write(path)
print(im.size, len(path),'chars', len(pl),'curves')
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {im.width} {im.height}" width="{im.width*2}" height="{im.height*2}"><rect width="100%" height="100%" fill="#03100a"/><path fill="#c9a24b" fill-rule="evenodd" d="{path}"/></svg>'
open(out+'.svg','w').write(svg)
