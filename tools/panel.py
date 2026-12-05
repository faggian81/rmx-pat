#!/usr/bin/env python3
"""Pannello comandi e pannello posteriore di RMX PaT per la scatola Amazon 25 x 19 x 11 cm.

Genera, da un'unica tabella di fori:
  docs/img/pannello-superiore.svg   vista del pannello con manopole e scritte
  docs/img/pannello-posteriore.svg  vista del retro, da fuori
  fab/pannello/dima-*.svg           dime 1:1 da stampare (A4, scala 100%)
  fab/pannello/*.dxf                fori e contorno per taglio laser/CNC

Unità: mm. Origine in alto a sinistra guardando il pezzo da fuori.
Pannello superiore: x verso destra, y dal bordo posteriore (alto) verso l'utente.

Scatola "Scatola Elettrica Blu in Alluminio 25x19x11 CM" (Amazon B0HJWBLZPZ):
il venditore non dà un disegno quotato. Le misure qui sotto sono quelle
dichiarate (250 x 190 x 110 mm): misura la scatola vera prima di forare e
correggi PANEL_W, PANEL_L, REAR_W e REAR_H. Il layout resta centrato.
"""
import math
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# ---------------------------------------------------------------- pannello superiore
PANEL_W = 250.0   # piano superiore (da misurare)
PANEL_L = 190.0   # profondità (da misurare)
REF_W = 250.0     # il layout è disegnato su queste misure e poi centrato
REF_L = 190.0
CASE_H = 110.0    # altezza esterna (da misurare)
EDGE = 12.0       # distanza minima dai bordi: i fianchi piegati occupano lo spazio sotto

# (nome, x, y, tipo, foro_mm o (w, h), etichetta, sotto-etichetta)
# tipo: pot (manopola piccola), big (manopola grande), enc, pad, tap, led, oled
# Layout a righe orizzontali (scelto da Enrico il 2026-12-05):
#   riga alta     display, LED, MIX, TAP          | colonna destra: selettore SCENE FX
#   riga centrale FILTER, FLANGER, CRUSH (grandi)   |                 DEPTH e BEAT
#   riga bassa    pad ROLL, KICK, CLAP, HAT, RELEASE e RELEASE FX
TOP = [
    ("OLED",    46, 38, "oled", (57.0, 29.0), "", ""),
    ("CLIP",    90, 28, "led",  8.0, "CLIP", ""),
    ("BEATLED", 90, 46, "led",  8.0, "BEAT", ""),
    ("MIX",    122, 40, "pot",  7.5, "MIX", "DRY · WET"),
    ("TAP",    160, 42, "tap", 24.0, "TAP", "TEMPO"),
    ("SCENE",  214, 42, "enc",  7.5, "SCENE FX", "ruota · premi ON/OFF"),
    ("FILTER",  36, 98, "big",  7.5, "FILTER", "LPF · OFF · HPF"),
    ("FLANGER", 86, 98, "big",  7.5, "FLANGER", ""),
    ("CRUSH",  136, 98, "big",  7.5, "CRUSH", "BIT · RATE"),
    ("DEPTH",  198, 100, "pot",  7.5, "DEPTH", ""),
    ("BEAT",   227, 100, "pot",  7.5, "BEAT", ""),
    ("PAD1",    30, 150, "pad", 30.0, "ROLL", "TIENI PREMUTO"),
    ("PAD2",    68, 150, "pad", 30.0, "KICK", "X-PAD"),
    ("PAD3",   106, 150, "pad", 30.0, "CLAP", "X-PAD"),
    ("PAD4",   144, 150, "pad", 30.0, "HAT", "X-PAD"),
    ("RELEASE",181, 150, "pot",  7.5, "RELEASE", "VINYL · ECHO · SPIN"),
    ("RELFX",  217, 150, "pad", 30.0, "RELEASE FX", ""),
]
# cornice stampata sul pannello attorno al selettore degli effetti: (x, y, w, h)
TOP_FRAMES = [(184, 15, 60, 107)]
# colore dell'anello delle manopole grandi
BIG_COLORS = {"FILTER": "#4fc3f7", "FLANGER": "#bf8cff", "CRUSH": "#ff9f0a"}

# ---------------------------------------------------------------- pannello posteriore
REAR_W = 250.0    # larghezza del retro (da misurare)
REAR_H = 110.0    # altezza del retro (da misurare)
# visto da fuori; y dal bordo superiore
REAR = [
    ("USB",     30, 60, "usb",  (13.0, 7.0), "USB", "firmware"),
    ("DC",      80, 55, "dc",    8.0, "12 V", "centrale +"),      # presa DC-022B 5,5x2,1, foro 7,8-8 mm
    ("SENDL",  140, 55, "rca",   10.0, "L", ""),
    ("SENDR",  162, 55, "rca",   10.0, "R", ""),
    ("RETL",   200, 55, "rca",   10.0, "L", ""),
    ("RETR",   222, 55, "rca",   10.0, "R", ""),
]
REAR_GROUPS = [("SEND IN", 151, 38), ("RETURN OUT", 211, 38)]

FONT = "DejaVu Sans, Arial, Helvetica, sans-serif"


def shift_top():
    dx = (PANEL_W - REF_W) / 2
    dy = (PANEL_L - REF_L) / 2
    return [(n, x + dx, y + dy, t, d, l, s) for n, x, y, t, d, l, s in TOP]


# ---------------------------------------------------------------- SVG helpers
def svg_open(w, h, page_w=None, page_h=None, ox=0, oy=0, bg=None):
    pw, ph = page_w or w, page_h or h
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}mm" height="{ph}mm" '
           f'viewBox="{-ox} {-oy} {pw} {ph}" font-family="{FONT}">']
    if bg:
        out.append(f'<rect x="{-ox}" y="{-oy}" width="{pw}" height="{ph}" fill="{bg}"/>')
    return out


def text(x, y, s, size=3.2, fill="#000", anchor="middle", weight="normal", ls=0):
    s = s.replace("&", "&amp;")
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" letter-spacing="{ls}">{s}</text>')


def cross(x, y, r, stroke="#000", w=0.15):
    return (f'<line x1="{x-r:.2f}" y1="{y:.2f}" x2="{x+r:.2f}" y2="{y:.2f}" stroke="{stroke}" stroke-width="{w}"/>'
            f'<line x1="{x:.2f}" y1="{y-r:.2f}" x2="{x:.2f}" y2="{y+r:.2f}" stroke="{stroke}" stroke-width="{w}"/>')


# ---------------------------------------------------------------- vista illustrata
def render_top_view():
    items = shift_top()
    W, L = PANEL_W, PANEL_L
    o = svg_open(W, L, W + 20, L + 20, 10, 10, bg="#ffffff")
    o.append(f'<rect x="0" y="0" width="{W}" height="{L}" rx="2" fill="#1d1f22" stroke="#000" stroke-width="0.6"/>')
    o.append(text(12, 9, "RMX", 6, "#fff", "start", "bold") + text(29.5, 9, "PaT", 6, "#4fc3f7", "start", "bold"))
    o.append(text(W - 12, 9, "REMIX STATION · DAISY", 2.6, "#888", "end", ls=0.4))
    dx, dy = (PANEL_W - REF_W) / 2, (PANEL_L - REF_L) / 2
    for fx, fy, fw, fh in TOP_FRAMES:
        o.append(f'<rect x="{fx+dx}" y="{fy+dy}" width="{fw}" height="{fh}" rx="3" fill="none" stroke="#4fc3f7" stroke-opacity="0.55" stroke-width="0.4"/>')
    for n, x, y, t, d, lab, sub in items:
        if t == "oled":
            w, h = d
            o.append(f'<rect x="{x-w/2-2:.2f}" y="{y-h/2-2:.2f}" width="{w+4}" height="{h+4}" rx="1.5" fill="#000" stroke="#444" stroke-width="0.4"/>')
            o.append(f'<rect x="{x-w/2+1:.2f}" y="{y-h/2+1:.2f}" width="{w-2}" height="{h-2}" fill="#05080c"/>')
            o.append(text(x, y - 3, "124.0 BPM", 6.5, "#e8f4ff", weight="bold"))
            o.append(text(x, y + 4.5, "BUILD UP · ECHO", 3.0, "#e8f4ff"))
            o.append(text(x, y + 10, "BEAT 1/2   MIX 60%", 2.6, "#9fb3c8"))
        elif t == "led":
            col = "#ff3b30" if n == "CLIP" else "#34c759"
            o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#9a9a9a"/><circle cx="{x}" cy="{y}" r="2.6" fill="{col}"/>')
            o.append(text(x + 6, y + 1, lab, 2.6, "#ccc", "start", "bold"))
        elif t == "enc":
            o.append(f'<circle cx="{x}" cy="{y}" r="16" fill="#2c2f33" stroke="#555" stroke-width="0.4"/>')
            for i in range(24):
                a = 2 * math.pi * i / 24
                o.append(f'<line x1="{x+17.5*math.cos(a):.2f}" y1="{y+17.5*math.sin(a):.2f}" '
                         f'x2="{x+19*math.cos(a):.2f}" y2="{y+19*math.sin(a):.2f}" stroke="#777" stroke-width="0.4"/>')
            o.append(f'<circle cx="{x}" cy="{y}" r="13" fill="#3a3e43"/>')
            o.append(f'<line x1="{x}" y1="{y-13}" x2="{x}" y2="{y-8}" stroke="#4fc3f7" stroke-width="1.2"/>')
            o.append(text(x, y + 25, lab, 2.8, "#fff", weight="bold"))
            o.append(text(x, y + 28.5, sub, 1.9, "#aaa"))
        elif t == "big":
            col = BIG_COLORS.get(n, "#fff")
            for i in range(11):
                a = math.radians(135 + 27 * i)
                o.append(f'<line x1="{x+19*math.cos(a):.2f}" y1="{y+19*math.sin(a):.2f}" '
                         f'x2="{x+21.5*math.cos(a):.2f}" y2="{y+21.5*math.sin(a):.2f}" stroke="#888" stroke-width="0.45"/>')
            o.append(f'<circle cx="{x}" cy="{y}" r="16" fill="#2c2f33" stroke="{col}" stroke-width="0.8"/>')
            o.append(f'<circle cx="{x}" cy="{y}" r="13.5" fill="#3a3e43"/>')
            o.append(f'<line x1="{x}" y1="{y-13.5}" x2="{x}" y2="{y-8}" stroke="{col}" stroke-width="1.4"/>')
            o.append(text(x, y + 27, lab, 3.2, "#fff", weight="bold"))
            if sub:
                o.append(text(x, y + 30.5, sub, 1.9, "#aaa"))
        elif t == "pot":
            for i in range(11):
                a = math.radians(135 + 27 * i)
                o.append(f'<line x1="{x+13*math.cos(a):.2f}" y1="{y+13*math.sin(a):.2f}" '
                         f'x2="{x+15*math.cos(a):.2f}" y2="{y+15*math.sin(a):.2f}" stroke="#888" stroke-width="0.35"/>')
            o.append(f'<circle cx="{x}" cy="{y}" r="10" fill="#3a3e43" stroke="#111" stroke-width="0.5"/>')
            o.append(f'<line x1="{x}" y1="{y}" x2="{x-6}" y2="{y-6}" stroke="#fff" stroke-width="0.9"/>')
            o.append(text(x, y + 19.5, lab, 2.8, "#fff", weight="bold"))
            if sub:
                o.append(text(x, y + 23, sub, 1.9, "#aaa"))
        elif t in ("pad", "tap"):
            r = d / 2
            fill = {"PAD1": "#ff9f0a", "RELFX": "#ff375f", "TAP": "#e5e5e5"}.get(n, "#4fc3f7")
            o.append(f'<circle cx="{x}" cy="{y}" r="{r+1.8:.2f}" fill="#111" stroke="#555" stroke-width="0.4"/>')
            o.append(f'<circle cx="{x}" cy="{y}" r="{r-1:.2f}" fill="{fill}"/>')
            o.append(f'<circle cx="{x}" cy="{y}" r="{r-3:.2f}" fill="#fff" fill-opacity="0.12"/>')
            if t == "tap":
                o.append(text(x, y + 1.2, lab, 3.4, "#111", weight="bold"))
                o.append(text(x, y + r + 5.5, sub, 2.2, "#aaa"))
            else:
                o.append(text(x, y + r + 6, lab, 2.8, "#fff", weight="bold"))
                if sub:
                    o.append(text(x, y + r + 9.5, sub, 1.9, "#aaa"))
    o.append(text(W / 2, L + 7, f"Pannello superiore {W:.1f} × {L:.1f} mm (lato utente in basso)", 3.2, "#333"))
    o.append("</svg>")
    return "\n".join(o)


def render_rear_view():
    W, H = REAR_W, REAR_H
    o = svg_open(W, H, W + 20, H + 20, 10, 10, bg="#ffffff")
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="1.5" fill="#1d1f22" stroke="#000" stroke-width="0.6"/>')
    for lab, x, y in REAR_GROUPS:
        o.append(text(x, y, lab, 2.8, "#fff", weight="bold"))
    for n, x, y, t, d, lab, sub in REAR:
        if t == "rca":
            col = "#ff453a" if lab == "R" else "#f2f2f2"
            o.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#c9a227"/><circle cx="{x}" cy="{y}" r="5" fill="{col}"/>'
                     f'<circle cx="{x}" cy="{y}" r="1.6" fill="#333"/>')
            o.append(text(x, y + 11, lab, 2.8, "#fff", weight="bold"))
        elif t == "din":
            o.append(f'<circle cx="{x}" cy="{y}" r="10" fill="#aaa"/><circle cx="{x}" cy="{y}" r="7.5" fill="#222"/>')
            for a in (-90, -45, 0, -135, -180):
                ar = math.radians(a)
                o.append(f'<circle cx="{x+4.5*math.cos(ar):.2f}" cy="{y+4.5*math.sin(ar):.2f}" r="0.7" fill="#ccc"/>')
            for sx in (-12.5, 12.5):
                o.append(f'<circle cx="{x+sx}" cy="{y}" r="1.4" fill="#888"/>')
            o.append(text(x, y + 16, lab, 2.8, "#fff", weight="bold"))
        elif t == "dc":
            o.append(f'<circle cx="{x}" cy="{y}" r="{d/2}" fill="#000" stroke="#888" stroke-width="0.5"/><circle cx="{x}" cy="{y}" r="1" fill="#888"/>')
            o.append(text(x, y - 7, lab, 2.8, "#fff", weight="bold"))
            o.append(text(x, y + 9, "centrale +", 1.9, "#aaa"))
        elif t == "usb":
            w, h = d
            o.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="1" fill="#000" stroke="#888" stroke-width="0.5"/>')
            o.append(text(x, y - 7, lab, 2.8, "#fff", weight="bold"))
            o.append(text(x, y + 9, sub, 1.9, "#aaa"))
    o.append(text(W / 2, H + 7, f"Retro visto da fuori {W:.0f} × {H:.0f} mm", 3.2, "#333"))
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- dime 1:1
A4W, A4H = 297.0, 210.0


def hole_desc(t, d):
    if isinstance(d, tuple):
        return f"{d[0]:g}×{d[1]:g}"
    return f"Ø{d:g}"


def template(title, W, H, items, note_lines, page, x0, x1, part, nparts, overlap):
    """Una pagina della dima: mostra solo la striscia x0..x1 del pezzo."""
    pw, ph = page
    ox, oy = (pw - (x1 - x0)) / 2 - x0, 24.0
    o = svg_open(W, H, pw, ph, ox, oy, bg="#ffffff")
    cx = (x0 + x1) / 2
    o.append(text(cx, -16, f"{title}" + (f" · foglio {part} di {nparts}" if nparts > 1 else ""), 4.0, weight="bold"))
    o.append(text(cx, -10.5, "Stampa al 100% (scala reale, NON \"adatta alla pagina\"). Controlla la riga da 100 mm.", 2.6))
    o.append(f'<clipPath id="c{part}"><rect x="{x0}" y="-3" width="{x1-x0}" height="{H+6}"/></clipPath><g clip-path="url(#c{part})">')
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="none" stroke="#000" stroke-width="0.25" stroke-dasharray="3 1.5"/>')
    for n, x, y, t, d, lab, sub in items:
        if isinstance(d, tuple):
            w, h = d
            o.append(f'<rect x="{x-w/2:.2f}" y="{y-h/2:.2f}" width="{w}" height="{h}" fill="none" stroke="#000" stroke-width="0.25"/>')
            o.append(cross(x, y, 3))
            r = h / 2
        else:
            r = d / 2
            o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="none" stroke="#000" stroke-width="0.25"/>')
            o.append(cross(x, y, r + 2))
            o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.5" fill="#000"/>')
            if t == "din":
                for sx in (-12.5, 12.5):
                    o.append(f'<circle cx="{x+sx:.2f}" cy="{y:.2f}" r="1.6" fill="none" stroke="#000" stroke-width="0.2" stroke-dasharray="0.8 0.6"/>')
        name = lab or n
        o.append(text(x, y - r - 2.2, f"{name} {hole_desc(t, d)}", 2.3, "#c00"))
        o.append(text(x, y + r + 4.2, f"x{x:.1f} y{y:.1f}", 1.9, "#555"))
    for xo in overlap:
        if x0 < xo < x1:
            o.append(f'<line x1="{xo}" y1="-3" x2="{xo}" y2="{H+3}" stroke="#06c" stroke-width="0.3" stroke-dasharray="1 1"/>')
            o.append(text(xo, H + 6, "sovrapponi qui all'altro foglio", 2.2, "#06c"))
    o.append("</g>")
    # riga di controllo 100 mm
    by = H + 14
    rx = x0 + 2
    o.append(f'<line x1="{rx}" y1="{by}" x2="{rx+100}" y2="{by}" stroke="#000" stroke-width="0.3"/>')
    for i in range(0, 101, 10):
        o.append(f'<line x1="{rx+i}" y1="{by-2}" x2="{rx+i}" y2="{by}" stroke="#000" stroke-width="0.25"/>')
    o.append(text(rx + 50, by + 4, "100 mm", 2.6))
    for i, line in enumerate(note_lines):
        o.append(text(rx, by + 10 + i * 4, line, 2.4, "#333", "start"))
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- DXF R12
def dxf(W, H, items):
    e = []

    def line(x1, y1, x2, y2, layer):
        e.extend(["0", "LINE", "8", layer, "10", f"{x1:.3f}", "20", f"{y1:.3f}", "11", f"{x2:.3f}", "21", f"{y2:.3f}"])

    def circle(x, y, r, layer):
        e.extend(["0", "CIRCLE", "8", layer, "10", f"{x:.3f}", "20", f"{y:.3f}", "40", f"{r:.3f}"])

    # DXF ha y verso l'alto: ribalto
    for (x1, y1, x2, y2) in ((0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)):
        line(x1, H - y1, x2, H - y2, "CONTORNO")
    for n, x, y, t, d, lab, sub in items:
        yy = H - y
        if isinstance(d, tuple):
            w, h = d
            pts = [(x - w/2, yy - h/2), (x + w/2, yy - h/2), (x + w/2, yy + h/2), (x - w/2, yy + h/2)]
            for i in range(4):
                line(*pts[i], *pts[(i + 1) % 4], "FORI")
        else:
            circle(x, yy, d / 2, "FORI")
            if t == "din":
                circle(x - 12.5, yy, 1.6, "FORI_DA_VERIFICARE")
                circle(x + 12.5, yy, 1.6, "FORI_DA_VERIFICARE")
    return "\n".join(["0", "SECTION", "2", "ENTITIES"] + e + ["0", "ENDSEC", "0", "EOF"]) + "\n"


def main():
    img = os.path.join(ROOT, "docs", "img")
    fab = os.path.join(ROOT, "fab", "pannello")
    os.makedirs(img, exist_ok=True)
    os.makedirs(fab, exist_ok=True)
    top = shift_top()
    files = {
        os.path.join(img, "pannello-superiore.svg"): render_top_view(),
        os.path.join(img, "pannello-posteriore.svg"): render_rear_view(),
        os.path.join(fab, "pannello-superiore.dxf"): dxf(PANEL_W, PANEL_L, top),
        os.path.join(fab, "pannello-posteriore.dxf"): dxf(REAR_W, REAR_H, REAR),
    }
    # dime 1:1 divise in due fogli A4 con una striscia in comune
    top_notes = ["Rettangolo tratteggiato = bordo del piano: allinealo agli spigoli della scatola.",
                 "Pulsanti 24/30 mm: fresa a tazza o punta a gradini, poi lima.",
                 "Finestra OLED: 4 fori Ø3 negli angoli, poi traforo e lima."]
    rear_notes = ["Bordo superiore tratteggiato = spigolo alto del retro.",
                  "Foro 12 V da 8 mm: presa DC da pannello (DC-022B), collegata a J901 con due fili."]
    a, b = PANEL_W / 2 - 15, PANEL_W / 2 + 15
    for i, (x0, x1) in enumerate(((0, b), (a, PANEL_W)), 1):
        files[os.path.join(fab, f"dima-superiore-{i}.svg")] = template(
            "RMX PaT · piano superiore (scatola 25x19x11)", PANEL_W, PANEL_L, top, top_notes,
            (A4H, A4W), x0 - 3, x1 + 3, i, 2, (a, b))
    files[os.path.join(fab, "dima-posteriore-1.svg")] = template(
        "RMX PaT · retro visto da FUORI", REAR_W, REAR_H, REAR, rear_notes,
        (A4W, A4H), -3, REAR_W + 3, 1, 1, ())
    if os.path.exists(os.path.join(fab, "dima-posteriore-2.svg")):
        os.remove(os.path.join(fab, "dima-posteriore-2.svg"))
    for old in ("dima-superiore.svg", "dima-posteriore.svg"):
        if os.path.exists(os.path.join(fab, old)):
            os.remove(os.path.join(fab, old))
    for path, content in files.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print("scritto", os.path.relpath(path, ROOT))
    check(top)


def check(top):
    """Controlli: distanza tra i fori, margini dal bordo, profondità sotto il pannello."""
    ext = {"pot": 11, "big": 17, "enc": 22, "pad": 17, "tap": 14, "led": 4.5, "oled": 0}
    ok = True
    for i, a in enumerate(top):
        ra = ext[a[3]] if a[3] != "oled" else max(a[4]) / 2 + 2
        for b in top[i + 1:]:
            rb = ext[b[3]] if b[3] != "oled" else max(b[4]) / 2 + 2
            dist = math.hypot(a[1] - b[1], a[2] - b[2])
            if dist < ra + rb + 1:
                print(f"ATTENZIONE: {a[0]} e {b[0]} troppo vicini ({dist:.1f} mm)")
                ok = False
        hx, hy = (a[4][0] / 2 + 2, a[4][1] / 2 + 2) if a[3] == "oled" else (ra, ra)
        m = min(a[1] - hx, PANEL_W - a[1] - hx, a[2] - hy, PANEL_L - a[2] - hy)
        if m < EDGE:
            print(f"ATTENZIONE: {a[0]} a {m:.1f} mm dal bordo")
            ok = False
    # altezza interna: fianchi meno spessore del piano e della piastra di fondo
    print(f"spazio sotto il pannello circa {CASE_H - 2 - 2:.0f} mm ovunque")
    print("controlli superati" if ok else "CONTROLLI NON SUPERATI")


if __name__ == "__main__":
    main()
