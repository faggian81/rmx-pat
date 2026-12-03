"""Crea simbolo e footprint del Daisy Seed2 DFM in formato KiCad 7 (kicad/rmx.kicad_sym, kicad/rmx.pretty).

La libreria Electrosmith in kicad/lib/DaisyKiCad è in formato KiCad 9: questo script ne prende
piazzole, nomi dei pin e serigrafia e li riscrive in un formato che si apre da KiCad 7 in su.
Il simbolo è riscritto con i tipi dei pin corretti per l'ERC (3V3_D e 3V3_A sono uscite del modulo).
"""
import os

from sexpr import Q, dump, find, first, parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "kicad", "lib", "DaisyKiCad")
OUT_SYM = os.path.join(ROOT, "kicad", "rmx.kicad_sym")
OUT_FP = os.path.join(ROOT, "kicad", "rmx.pretty", "DAISY_SEED2_DFM_PTH.kicad_mod")


def font(size=1.27):
    return ["effects", ["font", ["size", size, size]]]


def footprint():
    src = parse(open(os.path.join(SRC, "Daisy-Boards.pretty", "DAISY_SEED2_DFM_PTH.kicad_mod"),
                     encoding="utf-8").read())
    fp = ["footprint", Q("DAISY_SEED2_DFM_PTH"), ["version", 20221018], ["generator", "pcbnew"],
          ["layer", Q("F.Cu")],
          ["descr", Q("Daisy Seed2 DFM, piazzole passanti a passo 1,27 mm (da DaisyKiCad, Electrosmith, MIT)")],
          ["attr", "through_hole"],
          ["fp_text", "reference", Q("REF**"), ["at", 27.6, 1.5], ["layer", Q("F.SilkS")],
           ["effects", ["font", ["size", 1, 1], ["thickness", 0.15]]]],
          ["fp_text", "value", Q("Daisy_Seed2_DFM"), ["at", 27.6, -14], ["layer", Q("F.Fab")],
           ["effects", ["font", ["size", 1, 1], ["thickness", 0.15]]]]]
    for t in find(src, "fp_text"):
        if t[1] == "user" and first(t, "layer")[1] == "F.SilkS":
            at = first(t, "at")
            fp.append(["fp_text", "user", Q(t[2]), ["at"] + [float(v) for v in at[1:]],
                       ["layer", Q("F.SilkS")], ["effects", ["font", ["size", 1, 1], ["thickness", 0.15]]]])
    pads = [(float(first(p, "at")[1]), float(first(p, "at")[2]),
             float(first(p, "size")[1]) / 2 + 0.25, float(first(p, "size")[2]) / 2 + 0.25)
            for p in find(src, "pad")]

    def over_pad(x0, y0, x1, y1):
        """True se il tratto passa a meno di 0,25 mm (più metà linea) da una piazzola."""
        for k in range(21):
            x, y = x0 + (x1 - x0) * k / 20, y0 + (y1 - y0) * k / 20
            if any(abs(x - px) < hx and abs(y - py) < hy for px, py, hx, hy in pads):
                return True
        return False
    for ln in find(src, "fp_line"):
        s, e = first(ln, "start"), first(ln, "end")
        if over_pad(float(s[1]), float(s[2]), float(e[1]), float(e[2])):
            continue                     # serigrafia sopra le piazzole: il produttore la taglierebbe
        fp.append(["fp_line", ["start", float(s[1]), float(s[2])], ["end", float(e[1]), float(e[2])],
                   ["stroke", ["width", 0.15], ["type", "solid"]], ["layer", Q("F.SilkS")]])
    # contorno del modulo su F.Fab e cortile a 0,5 mm
    x0, y0, x1, y1 = 0.0, -28.0, 55.245, 0.0
    fp.append(["fp_rect", ["start", x0, y0], ["end", x1, y1], ["stroke", ["width", 0.1], ["type", "solid"]],
               ["fill", "none"], ["layer", Q("F.Fab")]])
    fp.append(["fp_rect", ["start", x0 - 0.5, y0 - 0.5], ["end", x1 + 0.5, y1 + 0.5],
               ["stroke", ["width", 0.05], ["type", "solid"]], ["fill", "none"], ["layer", Q("F.CrtYd")]])
    for p in find(src, "pad"):
        at, size = first(p, "at"), first(p, "size")
        fp.append(["pad", Q(p[1]), "thru_hole", "roundrect",
                   ["at", float(at[1]), float(at[2])],
                   ["size", float(size[1]), float(size[2])], ["drill", float(first(p, "drill")[1])],
                   ["layers", Q("*.Cu"), Q("*.Mask")], ["roundrect_rratio", 0.25]])
    fp.append(["model", Q("${KIPRJMOD}/kicad/3d/Daisy_Seed2_DFM.wrl"),   # creato da tools/models3d.py
               ["offset", ["xyz", 0, 0, 0]], ["scale", ["xyz", 1, 1, 1]], ["rotate", ["xyz", 0, 0, 0]]])
    os.makedirs(os.path.dirname(OUT_FP), exist_ok=True)
    with open(OUT_FP, "w", encoding="utf-8") as f:
        f.write(dump(fp) + "\n")
    return len(find(src, "pad"))


# pin -> (nome, tipo, lato); lato L = sinistra, R = destra
def pin_table():
    lib = parse(open(os.path.join(SRC, "Daisy-Boards.kicad_sym"), encoding="utf-8").read())
    sym = [s for s in find(lib, "symbol") if s[1] == "Daisy_Seed2_DFM"][0]
    pins = {}
    for u in find(sym, "symbol"):
        for p in find(u, "pin"):
            pins[first(p, "number")[1]] = first(p, "name")[1]
    return pins


# Simboli presi dalle librerie di KiCad 7 e copiati nella libreria del progetto: in KiCad 10
# non ci sono più (TMA-1212D in Converter_DCDC, G6K-2 in Relay) e l'ERC li segnalerebbe mancanti.
COPIED = [("Converter_DCDC", "TMA-1212D"), ("Relay", "G6K-2")]
KICAD_SYMDIR = os.environ.get("KICAD_SYMBOL_DIR", "/usr/share/kicad/symbols")


def copied_symbols():
    from sexpr import SymbolLib
    out = []
    for lib, name in COPIED:
        out.append(SymbolLib(os.path.join(KICAD_SYMDIR, f"{lib}.kicad_sym")).flat(name))
    return out


def symbol(pins):
    left, right = [], []
    for num, name in sorted(pins.items(), key=lambda kv: (kv[0][0], int(kv[0][1:]))):
        if name == "VIN":
            left.append((num, name, "power_in"))
        elif name in ("3V3_D", "3V3_A"):
            # un solo pin power_out per rete: i doppioni sono passivi, se no l'ERC segnala due uscite unite
            kind = "passive" if any(n == name for _, n, _ in left) else "power_out"
            left.append((num, name, kind))
        elif name == "GND":
            left.append((num, name, "power_in"))
        elif name.startswith("AUDIO_IN"):
            left.append((num, name, "input"))
        elif name.startswith("AUDIO_OUT"):
            left.append((num, name, "output"))
        elif name == "AUDIO_VCOM":
            left.append((num, name, "passive"))
        else:
            right.append((num, name, "bidirectional"))
    order = {"VIN": 0, "3V3_D": 1, "3V3_A": 2, "AUDIO_IN_1": 3, "AUDIO_IN_2": 4, "AUDIO_VCOM": 5,
             "AUDIO_OUT_1+": 6, "AUDIO_OUT_1-": 7, "AUDIO_OUT_2+": 8, "AUDIO_OUT_2-": 9, "GND": 10}
    left.sort(key=lambda t: (order[t[1]], t[0]))
    right.sort(key=lambda t: int(t[1][1:]))
    n = max(len(left), len(right))
    h = (n + 1) * 2.54
    top = round(h / 2 / 2.54) * 2.54
    body = ["symbol", Q("Daisy_Seed2_DFM_0_1"),
            ["rectangle", ["start", -15.24, top], ["end", 15.24, top - h],
             ["stroke", ["width", 0.254], ["type", "default"]], ["fill", ["type", "background"]]]]
    unit = ["symbol", Q("Daisy_Seed2_DFM_1_1")]
    for side, items, x, ang in (("L", left, -20.32, 0), ("R", right, 20.32, 180)):
        for i, (num, name, kind) in enumerate(items):
            y = top - 2.54 * (i + 1)
            unit.append(["pin", kind, "line", ["at", x, round(y, 2), ang], ["length", 5.08],
                         ["name", Q(name), font()], ["number", Q(num), font()]])
    sym = ["symbol", Q("Daisy_Seed2_DFM"), ["in_bom", "yes"], ["on_board", "yes"],
           ["property", Q("Reference"), Q("U"), ["at", -15.24, top + 1.27, 0], ["effects", ["font", ["size", 1.27, 1.27]], ["justify", "left"]]],
           ["property", Q("Value"), Q("Daisy_Seed2_DFM"), ["at", 15.24, top + 1.27, 0], ["effects", ["font", ["size", 1.27, 1.27]], ["justify", "right"]]],
           ["property", Q("Footprint"), Q("rmx:DAISY_SEED2_DFM_PTH"), ["at", 0, top - h - 2.54, 0], ["effects", ["font", ["size", 1.27, 1.27]], "hide"]],
           ["property", Q("Datasheet"), Q("https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed2-dfm/Daisy_Seed2_DFM_v1-0-12.pdf"),
            ["at", 0, top - h - 5.08, 0], ["effects", ["font", ["size", 1.27, 1.27]], "hide"]],
           body, unit]
    lib = ["kicad_symbol_lib", ["version", 20220914], ["generator", "rmx_gen"], sym] + copied_symbols()
    with open(OUT_SYM, "w", encoding="utf-8") as f:
        f.write(dump(lib) + "\n")
    return len(left) + len(right)


if __name__ == "__main__":
    print(f"footprint: {footprint()} piazzole -> {os.path.relpath(OUT_FP, ROOT)}")
    print(f"simbolo: {symbol(pin_table())} pin -> {os.path.relpath(OUT_SYM, ROOT)}")
