"""Före/efter-hjälten på startsidan: samma påhittade hål 7 två gånger.

"Efter" = hålet ur den målade påhittade banan (samma utklipp som hålrullen, högre upplösning).
"Före"  = samma hål ritat som en stel, gammaldags banguide: platta färger, clipart-träd,
          kantiga konturer och avståndsskivor. Formerna tas ur efter-bilden, så att de två
          bilderna ligger exakt på varandra när reglaget dras.

Kör:  python hemsida/verktyg/fore_efter.py /mnt/project-files/tacada/hemsida/fiktiv-bana/bana.png
Kräver numpy, scipy och opencv (pip install scipy opencv-python-headless).
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).parent))
import fiktiva_hal  # noqa: E402

UT = Path(__file__).resolve().parents[1] / "public" / "img" / "fore-efter"
TYPSNITT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def efterbild(kalla):
    Image.MAX_IMAGE_PIXELS = None
    fiktiva_hal.HOJD = 1600
    im = Image.open(kalla).convert("RGB")
    tee, green, halv = fiktiva_hal.HAL["hal-07"]
    return fiktiva_hal.klipp(im, tee, green, halv)


def masker(efter):
    a = np.asarray(efter).astype(np.float32)
    R, G, B, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    g = (R + G + B) / 3
    m = cv2.blur(g, (13, 13)); m2 = cv2.blur(g * g, (13, 13))
    std = np.sqrt(np.clip(m2 - m * m, 0, None))
    grn = (G > R * 1.15) & (G > B * 1.3)
    cap = al > 128
    bunk = (R > 170) & (B > 140) & cap
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))

    def storsta(mk):
        lab, n = ndi.label(mk)
        if n == 0:
            return mk
        return lab == 1 + int(np.argmax(ndi.sum(mk, lab, range(1, n + 1))))

    fair = (std < 14) & grn & (G > 85) & cap
    fu = cv2.morphologyEx(cv2.medianBlur((fair * 255).astype(np.uint8), 15), cv2.MORPH_OPEN, k(31))
    lab, n = ndi.label(fu > 0)
    delar = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        delar.append((len(ys), ys.min(), ys.max(), xs.min(), xs.max(), i))
    delar.sort(reverse=True)
    fw = lab == delar[0][5]
    fw = ndi.binary_fill_holes(cv2.morphologyEx((fw * 255).astype(np.uint8), cv2.MORPH_CLOSE, k(41)) > 0)
    tees = [(d[1], d[2], d[3], d[4]) for d in delar[1:] if d[1] > 1250 and d[0] > 1500]
    cor = ((std < 16) & grn & cap) | fw | bunk
    cu = cv2.morphologyEx((cor * 255).astype(np.uint8), cv2.MORPH_CLOSE, k(45))
    cu = cv2.morphologyEx(cu, cv2.MORPH_OPEN, k(45))
    cor = ndi.binary_fill_holes(storsta(cu > 0))
    return fw, cor, bunk, cap, tees


def forebild(efter):
    fw, cor, bunk, cap, tees = masker(efter)
    H, W = fw.shape; S = 2
    bgr = lambda h: (int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16))
    ink = bgr("#1f3a1f")

    def poly(mask, eps):
        cs, _ = cv2.findContours((mask * 255).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return [cv2.approxPolyDP(c, eps, True) * S for c in cs if cv2.contourArea(c) > 150]

    img = np.full((H * S, W * S, 3), 255, np.uint8)
    cp = poly(cap, 4)
    cv2.fillPoly(img, cp, bgr("#4f8a3a"))
    rng = np.random.default_rng(7)
    treem = cap & ~cor
    pts = []
    for y in range(0, H, 17):
        for x in range(0, W, 17):
            xx, yy = int(x + rng.uniform(-4, 4)), int(y + rng.uniform(-4, 4))
            if 0 <= xx < W and 0 <= yy < H and treem[yy, xx]:
                pts.append((yy, xx))
    for yy, xx in sorted(pts):
        r = int(rng.uniform(11, 14)) * S; c = (xx * S, yy * S)
        cv2.circle(img, (c[0] + 3 * S, c[1] + 3 * S), r, bgr("#2b5a22"), -1, cv2.LINE_AA)
        cv2.circle(img, c, r, bgr("#3f7f2e"), -1, cv2.LINE_AA)
        cv2.circle(img, (c[0] - r // 3, c[1] - r // 3), r // 3, bgr("#5fa344"), -1, cv2.LINE_AA)
        cv2.circle(img, c, r, ink, S, cv2.LINE_AA)
    co = poly(cor, 7)
    cv2.fillPoly(img, co, bgr("#7fb446")); cv2.polylines(img, co, True, ink, 2 * S, cv2.LINE_AA)
    fp = poly(fw, 5)
    fm = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(fm, fp, 255)
    yy, xx = np.mgrid[0:H * S, 0:W * S]
    rand = ((xx + yy) // (14 * S)) % 2 == 0
    img[(fm > 0) & rand] = bgr("#a8d468"); img[(fm > 0) & ~rand] = bgr("#b9df7c")
    cv2.polylines(img, fp, True, ink, 2 * S, cv2.LINE_AA)
    for (y0, y1, x0, x1) in tees:
        cv2.rectangle(img, (x0 * S, y0 * S), (x1 * S, y1 * S), bgr("#b9df7c"), -1)
        cv2.rectangle(img, (x0 * S, y0 * S), (x1 * S, y1 * S), ink, 2 * S)
    bp = [p for p in poly(bunk, 2.5) if p[:, 0, 1].max() < 1200 * S]
    cv2.fillPoly(img, bp, bgr("#f3e3a1")); cv2.polylines(img, bp, True, ink, 2 * S, cv2.LINE_AA)
    cv2.polylines(img, cp, True, ink, 2 * S, cv2.LINE_AA)
    # Rak avståndslinje från tee till flaggan, som i många äldre banguider.
    t, gp = (285 * S, 1395 * S), (282 * S, 300 * S)
    cv2.line(img, t, gp, (255, 255, 255), 3 * S, cv2.LINE_AA)
    cv2.line(img, gp, (gp[0], gp[1] - 46 * S), (30, 30, 30), 2 * S, cv2.LINE_AA)
    tri = np.array([[gp[0], gp[1] - 46 * S], [gp[0] + 26 * S, gp[1] - 38 * S], [gp[0], gp[1] - 30 * S]], np.int32)
    cv2.fillPoly(img, [tri], (40, 40, 220))
    ut = Image.fromarray(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)[..., ::-1])
    d = ImageDraw.Draw(ut); f = ImageFont.truetype(TYPSNITT, 22)
    for y, txt in [(640, "100"), (870, "150"), (1100, "200")]:
        d.ellipse((283 - 24, y - 24, 283 + 24, y + 24), fill="white", outline=(31, 58, 31), width=3)
        d.text((283 - d.textlength(txt, font=f) / 2, y - 13), txt, font=f, fill=(20, 20, 20))
    return ut


def main(kalla):
    UT.mkdir(parents=True, exist_ok=True)
    efter = efterbild(kalla)
    efter.save(UT / "hal-07-efter.webp", quality=86, method=6)
    forebild(efter).save(UT / "hal-07-fore.webp", quality=88, method=6)
    print("klart", efter.size)


if __name__ == "__main__":
    main(sys.argv[1])
