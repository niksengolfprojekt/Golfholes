"""Snedvy av ett hål från tee (t.ex. 45°), ritad med kod – 0 AI-krediter.

Den färdiga hålbilden (ovanifrån) läggs som yta på Lantmäteriets höjdmodell och laserträd,
och kameran ställs bakom tee och tittar nedåt mot hålet. Formen kommer därför helt från
mätdata och målningen; ingenting hittas på.

    python verktyg/snedvy.py klubbar/glasriket/hal-02.yaml <hålbild ovanifrån> ut.png [--vinkel 45]
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from golfholes.hole import Hole  # noqa: E402
from golfholes.render import flygfilm as ff  # noqa: E402
from golfholes.render.foto import fotounderlag, orto_for  # noqa: E402

BOTTEN = np.array([16, 32, 46], np.float32)  # Djupglas


def _geo_till_bild(px):
    pts = [(0.0, 0.0), (100.0, 0.0), (0.0, 100.0)]
    e0, n0 = 491000.0, 6305000.0
    src = np.array([[e0 + a, n0 + b, 1.0] for a, b in pts])
    dst = np.array([px(e0 + a, n0 + b) for a, b in pts])
    return np.linalg.solve(src, dst)  # [e, n, 1] @ M = [x, y]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("hal")
    ap.add_argument("bild")
    ap.add_argument("ut")
    ap.add_argument("--vinkel", type=float, default=45.0)
    ap.add_argument("--bakom", type=float, default=70.0, help="meter bakom bakre tee")
    ap.add_argument("--sikte", type=float, default=0.5, help="var mitten av bilden hamnar (0 = tee, 1 = green)")
    ap.add_argument("--fov", type=float, default=42.0)
    ap.add_argument("--bredd", type=int, default=1200)
    ap.add_argument("--hojd", type=int, default=1800)
    ap.add_argument("--laser", default="/mnt/project-files/glasriket/lantmateriet/laser")
    a = ap.parse_args()

    hf = Path(a.hal)
    hole = Hole.from_yaml(hf)
    data = Path("data") / hf.parent.name
    orto = orto_for(data)
    orto = orto if orto.exists() else sorted((data / "orto").glob("*.tif"))[0]
    dem = sorted((data / "hojd").glob("*.tif"))[0]
    laz = sorted(Path(a.laser).glob("*.laz"))
    malning = Image.open(a.bild).convert("RGBA")
    _, px = fotounderlag(hole, orto, malning.height)
    M = _geo_till_bild(px)

    bbox = ff.hal_bbox(hole, 260.0)
    scen = ff.bygg_scen(orto, dem, laz[-1] if laz else None, bbox, 0.25)
    # Ytan: målningen i stället för ortofotot
    h, w = scen.rgb.shape[:2]
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    E = scen.e0 + (xx + 0.5) * scen.rgb_res
    N = scen.n0 - (yy + 0.5) * scen.rgb_res
    X = E * M[0, 0] + N * M[1, 0] + M[2, 0]
    Y = E * M[0, 1] + N * M[1, 1] + M[2, 1]
    m = np.asarray(malning).astype(np.float32)
    rgb = np.stack([ff._bilinjar(m[..., c], X - 0.5, Y - 0.5) for c in range(4)], -1)
    inne = (X >= 0) & (Y >= 0) & (X < m.shape[1]) & (Y < m.shape[0])
    alfa = np.where(inne, rgb[..., 3] / 255.0, 0.0)[..., None]
    scen.rgb = (rgb[..., :3] * alfa + BOTTEN * (1 - alfa)).clip(0, 255).astype(np.uint8)
    # Träd utanför bilden plattas till, så att inga mörka klumpar sticker upp ur bakgrunden
    k = scen.rgb_res / scen.res
    a_grid = np.asarray(Image.fromarray((alfa[..., 0] * 255).astype(np.uint8)).resize(scen.H.shape[::-1], Image.BILINEAR)) / 255.0
    scen.H = (scen.mark + (scen.H - scen.mark) * np.clip(a_grid * 1.5, 0, 1)).astype(np.float32)
    scen.pyr = [(b, ff._blockmax(scen.H, b)) for b in (4, 16, 64)]
    del k

    tee = max(hole.tees, key=lambda t: t.length_m or 0).point
    gx = sum(p[0] for p in hole.green) / len(hole.green)
    gy = sum(p[1] for p in hole.green) / len(hole.green)
    dx, dy = gx - tee[0], gy - tee[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    sikte = (tee[0] + ux * L * a.sikte, tee[1] + uy * L * a.sikte)
    p = math.radians(a.vinkel)
    avst = a.bakom + L * a.sikte                       # horisontellt från kamera till siktpunkten
    mark = float(ff._bilinjar(scen.mark, np.array([(sikte[0] - scen.e0) / scen.res - 0.5]),
                              np.array([(scen.n0 - sikte[1]) / scen.res - 0.5]))[0])
    z = mark + avst * math.tan(p)
    kam = ff.Kamera(tee[0] - ux * a.bakom, tee[1] - uy * a.bakom, z, math.atan2(uy, ux), -p, dimma=0.0)
    ss = 1.5
    bild = ff.rendera(scen, kam, int(a.bredd * ss), int(a.hojd * ss), a.fov, sikt_m=1500.0)
    b = bild.astype(np.float32)
    papper = np.abs(b - ff.UTANFOR).max(-1) < 6   # utanför Lantmäteriets ruta → klubbens mörka botten
    b[papper] = BOTTEN
    Image.fromarray(b.astype(np.uint8)).resize((a.bredd, a.hojd), Image.LANCZOS).save(a.ut)
    print(a.ut, f"kamera {z - mark:.0f} m över siktpunkten, {avst:.0f} m bakom den")


if __name__ == "__main__":
    main()
