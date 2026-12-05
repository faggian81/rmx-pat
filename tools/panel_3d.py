#!/usr/bin/env python3
"""Modello 3D dell'effettiera: docs/3d/effettiera-3d.html (three.js, si apre nel browser).

Prende misure e posizioni dei comandi da tools/panel.py, le stesse delle dime,
e le inserisce nel modello tools/panel_3d.html. Dopo aver cambiato panel.py:
    python3 tools/panel_3d.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panel  # noqa: E402

ROOT = panel.ROOT


def main():
    keys = ("n", "x", "y", "t", "d", "lab", "sub")
    data = {
        "W": panel.PANEL_W, "L": panel.PANEL_L, "H": panel.CASE_H,
        "rearW": panel.REAR_W, "rearH": panel.REAR_H,
        "top": [dict(zip(keys, it)) for it in panel.shift_top()],
        "rear": [dict(zip(keys, it)) for it in panel.REAR],
        "groups": panel.REAR_GROUPS,
        "frames": [(fx + (panel.PANEL_W - panel.REF_W) / 2, fy + (panel.PANEL_L - panel.REF_L) / 2, fw, fh) for fx, fy, fw, fh in panel.TOP_FRAMES],
        "colors": panel.BIG_COLORS,
    }
    with open(os.path.join(ROOT, "tools", "panel_3d.html"), encoding="utf-8") as f:
        html = f.read()
    html = html.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False))
    out = os.path.join(ROOT, "docs", "3d", "effettiera-3d.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("scritto", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
