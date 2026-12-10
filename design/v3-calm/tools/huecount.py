import sys, numpy as np
from PIL import Image
NAMES = ["red","orange","yellow","lime","green","spring","cyan","azure","blue","violet","magenta","rose"]
def count(path, exempt=(5, 107, 1780, 686), smin=.28, vmin=.28, minpx=150):
    im = Image.open(path).convert("RGB"); a = np.asarray(im).astype(float)/255
    mask = np.ones(a.shape[:2], bool); x0,y0,x1,y1 = exempt; mask[y0:y1, x0:x1] = False
    hsv = np.asarray(im.convert("HSV")).astype(float)/255
    h, s, v = hsv[...,0]*360, hsv[...,1], hsv[...,2]
    ch = mask & (s >= smin) & (v >= vmin)
    bins = ((h[ch]+15) % 360 // 30).astype(int)
    hist = np.bincount(bins, minlength=12)
    present = [(NAMES[i], int(hist[i])) for i in range(12) if hist[i] >= minpx]
    return present, int(ch.sum()), int(mask.sum())
if __name__ == "__main__":
    for p in sys.argv[1:]:
        for mp in (150, 1500):
            pr, n, tot = count(p, minpx=mp)
            print(p.replace("/workspace/gaffer-themes/",""), f"minpx={mp}:", len(pr), pr, f"chromatic px={n} ({100*n/tot:.2f}% of chrome)")
