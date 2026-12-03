"""Genera rmx-pat.kicad_sch (formato KiCad 7) da netlist.py. Copiato dal mixer rotary4 e adattato."""
import os
import uuid as uuidlib

from netlist import BLOCKS, FLAGGED, OPAMP_UNITS, PARTS, POWER_NETS, check
from sexpr import Q, SymbolLib, dump, find, first, pins_of

PROJECT = "rmx-pat"
SYMDIR = os.environ.get(
    "KICAD_SYMBOL_DIR",
    "/usr/share/kicad/symbols")
OUT = os.path.join(os.path.dirname(__file__), "..", f"{PROJECT}.kicad_sch")

NS = uuidlib.UUID("2d7f6c1e-0000-4000-8000-726d78706174")


def uid(*key):
    return Q(str(uuidlib.uuid5(NS, "/".join(map(str, key)))))


ROOT = uid("root")
G = 2.54
STUB = 2.54

_libs = {}
_flat = {}


def lib_symbol(lib_id):
    if lib_id not in _flat:
        lib, name = lib_id.split(":")
        if lib not in _libs:
            path = (os.path.join(os.path.dirname(__file__), "..", "kicad", "rmx.kicad_sym")
                    if lib == "rmx" else os.path.join(SYMDIR, f"{lib}.kicad_sym"))
            _libs[lib] = SymbolLib(path)
        sym = _libs[lib].flat(name)
        sym[1] = Q(lib_id)
        _flat[lib_id] = sym
    return _flat[lib_id]


def outward(angle):
    return {0: (-1, 0), 90: (0, 1), 180: (1, 0), 270: (0, -1)}[int(angle) % 360]


def snap(v):
    return round(v / G) * G


def fmt(v):
    return float(round(v, 4))


def effects(size=1.27, hide=False, justify=None, bold=False):
    font = ["font", ["size", size, size]]
    if bold:
        font.append("bold")
    e = ["effects", font]
    if justify:
        e.append(["justify"] + justify)
    if hide:
        e.append("hide")
    return e


class Sheet:
    def __init__(self):
        self.items = []
        self.pwr_count = 0

    def symbol(self, lib_id, ref, value, x, y, unit=1, rot=0, footprint="", key=None, props_vis=True):
        sym = lib_symbol(lib_id)
        key = key or (ref, unit)
        node = ["symbol", ["lib_id", Q(lib_id)], ["at", fmt(x), fmt(y), rot], ["unit", unit],
                ["in_bom", "no" if ref[0] in "#H" else "yes"],
                ["on_board", "yes"], ["dnp", "no"], ["uuid", uid("sym", *key)]]
        values = {"Reference": ref, "Value": value, "Footprint": footprint}
        cs, sn = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[rot]
        for p in find(sym, "property"):
            name = p[1]
            if name.startswith("ki_"):
                continue
            at = first(p, "at")
            px, py = float(at[1]), -float(at[2])
            rx, ry = px * cs + py * sn, -px * sn + py * cs
            lib_hidden = any("hide" in e for e in find(p, "effects"))
            hidden = lib_hidden or name not in ("Reference", "Value") or not props_vis
            text = values.get(name, p[2])
            ang = (int(float(at[3])) + rot) % 180
            node.append(["property", Q(name), Q(text), ["at", fmt(x + rx), fmt(y + ry), ang],
                         effects(hide=hidden)])
        for num, plist in pins_of(sym).items():
            if any(u in (0, unit) for u, *_ in plist):
                node.append(["pin", Q(num), ["uuid", uid("pin", *key, num)]])
        node.append(["instances", ["project", Q(PROJECT),
                                   ["path", Q("/" + ROOT), ["reference", Q(ref)], ["unit", unit]]]])
        self.items.append(node)

    def wire(self, x1, y1, x2, y2):
        self.items.append(["wire", ["pts", ["xy", fmt(x1), fmt(y1)], ["xy", fmt(x2), fmt(y2)]],
                           ["stroke", ["width", 0], ["type", "default"]], ["uuid", uid("w", x1, y1, x2, y2)]])

    def label(self, net, x, y, d):
        ang = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}[d]
        just = ["left", "bottom"] if ang in (0, 90) else ["right", "bottom"]
        self.items.append(["label", Q(net), ["at", fmt(x), fmt(y), ang],
                           effects(justify=just), ["uuid", uid("lbl", net, x, y)]])

    def power(self, net, x, y, d):
        self.pwr_count += 1
        if net == "GND":
            rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
        else:
            rot = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
        self.symbol(f"power:{net}", f"#PWR{self.pwr_count:03d}", net, x, y, rot=rot,
                    key=("pwr", self.pwr_count))

    def text(self, s, x, y, size=2.54):
        self.items.append(["text", Q(s), ["at", fmt(x), fmt(y), 0],
                           effects(size=size, bold=True, justify=["left", "bottom"]),
                           ["uuid", uid("txt", s)]])

    def no_connect(self, x, y):
        self.items.append(["no_connect", ["at", fmt(x), fmt(y)], ["uuid", uid("nc", x, y)]])

    def rect(self, x1, y1, x2, y2):
        self.items.append(["rectangle", ["start", fmt(x1), fmt(y1)], ["end", fmt(x2), fmt(y2)],
                           ["stroke", ["width", 0], ["type", "dash"]], ["fill", ["type", "none"]],
                           ["uuid", uid("rect", x1, y1)]])


def item_unit(item):
    if isinstance(item, str):
        return item, 1
    ref, u = item
    return ref, OPAMP_UNITS[PARTS[ref]["value"]][u]


def item_geometry(ref, unit):
    """Pin dell'unità con direzione verso l'esterno e ingombro stimato."""
    p = PARTS[ref]
    sym = lib_symbol(p["lib"])
    pins = []
    for num, plist in pins_of(sym).items():
        for u, x, y, a in plist:
            if u in (0, unit) and num in p["pins"]:
                pins.append((num, x, -y, outward(a), p["pins"][num]))      # net None = non collegato
    xs, ys = [0.0], [0.0]
    for _, x, y, d, net in pins:
        ext = 6 if net in POWER_NETS or net is None else len(net) * 1.0 + 2
        xs += [x, x + d[0] * (STUB + ext)]
        ys += [y, y + d[1] * (STUB + ext)]
    xs += [-3, 9]
    ys += [-6, 6]
    return pins, (min(xs), min(ys), max(xs), max(ys))


def build():
    check()
    sh = Sheet()
    page_w, margin = 1000.0, 15.0
    bx, by, row_h, max_x = margin, margin + 5, 0.0, 0.0
    block_w = 300.0
    for title, items in BLOCKS:
        geo = [(item_unit(it), item_geometry(*item_unit(it))) for it in items]
        # layout a righe dentro il blocco
        placed, cx, cy, line_h, used_w = [], 0.0, 12.0, 0.0, 0.0
        for (ref, unit), (pins, (x0, y0, x1, y1)) in geo:
            w, h = x1 - x0 + 4, y1 - y0 + 4
            if cx + w > block_w and cx > 0:
                cx, cy, line_h = 0.0, cy + line_h, 0.0
            placed.append((ref, unit, pins, cx - x0, cy - y0))
            cx += w
            used_w = max(used_w, cx)
            line_h = max(line_h, h)
        bh = cy + line_h + 4
        bw = max(used_w, 80) + 6
        if bx + bw > page_w - margin:
            bx, by, row_h = margin, by + row_h + 8, 0.0
        sh.rect(bx, by, bx + bw, by + bh)
        sh.text(title, bx + 3, by + 7)
        for ref, unit, pins, ox, oy in placed:
            x, y = snap(bx + 3 + ox), snap(by + oy)
            p = PARTS[ref]
            sh.symbol(p["lib"], ref, p["value"], x, y, unit=unit, footprint=p["fp"])
            for num, px, py, d, net in pins:
                ax, ay = x + px, y + py
                if net is None:
                    sh.no_connect(ax, ay)
                    continue
                ex, ey = ax + d[0] * STUB, ay + d[1] * STUB
                sh.wire(ax, ay, ex, ey)
                if net in POWER_NETS:
                    sh.power(net, ex, ey, d)
                else:
                    sh.label(net, ex, ey, d)
        bx += bw + 8
        row_h = max(row_h, bh)
        max_x = max(max_x, bx)
    # PWR_FLAG sulle alimentazioni che arrivano da componenti passivi (jack, diodo, ferrite, DC-DC)
    fx, fy = snap(bx + 10), snap(by + 20)
    max_x = max(max_x, fx + 15.24 * len(FLAGGED) + 10)
    for i, net in enumerate(FLAGGED):
        x = fx + i * 15.24
        sh.symbol("power:PWR_FLAG", f"#FLG{i + 1:02d}", "PWR_FLAG", x, fy, key=("flg", i))
        sh.wire(x, fy, x, fy + 5.08)
        sh.power(net, x, fy + 5.08, (0, 1))
    page_h = by + row_h + margin + 40
    return sh, max_x + margin, page_h


def main():
    sh, pw, ph = build()
    used = sorted({it[1][1] for it in sh.items if it[0] == "symbol"})
    root = ["kicad_sch", ["version", 20230121], ["generator", "eeschema"], ["uuid", ROOT],
            ["paper", Q("User"), fmt(pw), fmt(ph)],
            ["title_block", ["title", Q("RMX PaT - scheda base v0 (Daisy Seed2 DFM, stadio audio, bypass, alimentazione)")],
             ["date", Q("2026-12-03")], ["rev", Q("0.1")],
             ["comment", 1, Q("Generato da tools/netlist.py: non modificare a mano")]],
            ["lib_symbols"] + [lib_symbol(u) for u in used]]
    root += sh.items
    root += [["sheet_instances", ["path", Q("/"), ["page", Q("1")]]]]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(dump(root) + "\n")
    print(f"scritto {os.path.normpath(OUT)} ({pw:.0f}x{ph:.0f} mm)")


if __name__ == "__main__":
    main()
