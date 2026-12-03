"""Modelli 3D semplici (VRML) per i componenti che la libreria 3D di KiCad 10 non ha.

Mancano: presa PJ-102AH (J901), convertitore TRACO TMA (U901), ferriti Murata BL01 (FB901/FB902)
e il Daisy Seed2 DFM (U101). Sono scatole e cilindri con le misure dei datasheet, solo per vedere
gli ingombri nel visualizzatore 3D: kicad/3d/*.wrl, collegati ai footprint con ${KIPRJMOD}.
"""
import math
import os

import pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "kicad", "3d")
FPDIR = os.environ.get("KICAD_FOOTPRINT_DIR", "/usr/share/kicad/footprints")
U = 2.54            # 1 unità VRML di KiCad = 0,1 pollici

BLACK, GREY, BLUE, GREEN, METAL, GOLD = (
    (0.10, 0.10, 0.10), (0.25, 0.25, 0.27), (0.15, 0.25, 0.55), (0.05, 0.35, 0.15),
    (0.75, 0.75, 0.78), (0.85, 0.70, 0.25))


def _shape(verts, faces, color):
    pts = ", ".join(f"{x / U:.4f} {-y / U:.4f} {z / U:.4f}" for x, y, z in verts)
    idx = ", ".join(" ".join(str(i) for i in f) + " -1" for f in faces)
    return (f"Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color[0]} {color[1]} {color[2]} }} }}\n"
            f"  geometry IndexedFaceSet {{ coord Coordinate {{ point [ {pts} ] }} coordIndex [ {idx} ] }} }}\n")


def box(x0, y0, x1, y1, z0, z1, color):
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return _shape(v, f, color)


def cyl_x(x0, x1, yc, zc, r, color, n=20):
    """Cilindro con l'asse lungo x (corpo di un componente assiale)."""
    v = []
    for x in (x0, x1):
        for k in range(n):
            a = 2 * math.pi * k / n
            v.append((x, yc + r * math.cos(a), zc + r * math.sin(a)))
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    f += [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return _shape(v, f, color)


def fab_box(lib, name):
    fp = pcbnew.FootprintLoad(os.path.join(FPDIR, f"{lib}.pretty"), name)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    xs, ys = [], []
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_Fab and g.GetClass() not in ("PCB_TEXT", "FP_TEXT"):
            gb = g.GetBoundingBox()
            xs += [pcbnew.ToMM(gb.GetLeft()), pcbnew.ToMM(gb.GetRight())]
            ys += [pcbnew.ToMM(gb.GetTop()), pcbnew.ToMM(gb.GetBottom())]
    return [min(xs), min(ys), max(xs), max(ys)], fp


def write(name, body):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".wrl"), "w", encoding="utf-8") as f:
        f.write("#VRML V2.0 utf8\n# generato da tools/models3d.py\n" + body)


def main():
    # J901 presa CUI PJ-102AH: 14,4 x 9,0 mm, alta 11 mm (datasheet Same Sky)
    (x0, y0, x1, y1), _ = fab_box("Connector_BarrelJack", "BarrelJack_CUI_PJ-102AH_Horizontal")
    write("BarrelJack_CUI_PJ-102AH", box(x0, y0, x1, y1, 0, 11.0, BLACK))
    # U901 TRACO TMA: SIP 19,5 x 6,0 mm, alto 10,2 mm
    (x0, y0, x1, y1), _ = fab_box("Converter_DCDC", "Converter_DCDC_TRACO_TMA-05xxD_12xxD_Dual_THT")
    write("TRACO_TMA", box(x0, y0, x1, y1, 0.5, 10.7, BLACK))
    # FB901/FB902 Murata BL01: cilindro D 3,6 x 5 mm a metà tra le piazzole (passo 10 mm)
    _, fp = fab_box("Inductor_THT", "L_Axial_L5.0mm_D3.6mm_P10.00mm_Horizontal_Murata_BL01RN1A2A2")
    pads = sorted(pcbnew.ToMM(p.GetPosition().x) for p in fp.Pads())
    mid = (pads[0] + pads[-1]) / 2
    write("Murata_BL01", cyl_x(mid - 2.5, mid + 2.5, 0, 1.8, 1.8, GREY)
          + box(pads[0] - 0.25, -0.25, pads[-1] + 0.25, 0.25, 1.55, 2.05, METAL))
    # U101 Daisy Seed2 DFM: scheda 55,245 x 28 mm su femmine 1,27 mm (circa 7 mm da terra)
    body = box(0, -28, 55.245, 0, 7.0, 8.6, BLUE)
    body += box(14, -22, 34, -6, 8.6, 10.2, METAL)            # processore e memorie
    body += box(51.0, -18.5, 56.5, -9.5, 8.6, 11.8, METAL)    # USB-C sul bordo
    for gx0, gy0 in ((0.6, -27.4), (0.6, -6.4), (40.0, -27.4), (40.0, -6.4)):
        body += box(gx0, gy0, gx0 + 6.6, gy0 + 2.6, 0, 7.0, BLACK)   # femmine 2x5 (indicative)
    write("Daisy_Seed2_DFM", body)
    print(f"modelli 3D scritti in {os.path.relpath(OUT, ROOT)}")


# footprint -> modello del progetto
MODELS = {
    "BarrelJack_CUI_PJ-102AH_Horizontal": "BarrelJack_CUI_PJ-102AH",
    "Converter_DCDC_TRACO_TMA-05xxD_12xxD_Dual_THT": "TRACO_TMA",
    "L_Axial_L5.0mm_D3.6mm_P10.00mm_Horizontal_Murata_BL01RN1A2A2": "Murata_BL01",
    "DAISY_SEED2_DFM_PTH": "Daisy_Seed2_DFM",
}


def attach(board):
    """Collega i modelli del progetto ai footprint della scheda; ritorna quanti."""
    n = 0
    for fp in board.GetFootprints():
        name = MODELS.get(fp.GetFPID().GetUniStringLibItemName())
        if not name:
            continue
        models = fp.Models()
        models.clear()
        m = pcbnew.FP_3DMODEL()
        m.m_Filename = "${KIPRJMOD}/kicad/3d/" + name + ".wrl"
        models.push_back(m)
        n += 1
    return n


if __name__ == "__main__":
    import gc
    gc.disable()                  # i footprint caricati da pcbnew non vanno liberati da Python
    main()
