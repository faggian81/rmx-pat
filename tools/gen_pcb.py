"""Genera il PCB a 2 strati della scheda base v0 (KiCad 7, metodo copiato dal mixer rotary4).

  place  : crea la scheda dalla netlist, piazza i componenti, esporta il DSN per Freerouting
  route  : importa lo sbroglio (SES), chiude con maze.py i collegamenti rimasti aperti,
           toglie gli spezzoni lasciati dall'autorouter
  finish : sistema i riferimenti, aggiunge i piani di massa e li riempie
  silk   : serigrafia pulita per il DFM del produttore
  drc    : DRC di KiCad, rapporto in build/drc.rpt

Disposizione (scheda 100 x 100 mm, origine in alto a sinistra):
  - Daisy Seed2 DFM in alto a destra, lato USB sul bordo destro;
  - connettore 12 V (XH 2 poli, verso la presa del retro) sul bordo destro sotto il Daisy;
    alimentazione sotto il Daisy;
  - connettori XH di FX SEND IN e FX RETURN OUT sul bordo sinistro, stadio audio e relay a sinistra;
  - connettore IDC 2x20 verso la breadboard sul bordo inferiore.
"""
import gc
import math
import os
import re
import sys
import types

import pcbnew

sys.path.insert(0, os.path.dirname(__file__))
from sexpr import find, first, parse  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJECT = "rmx-pat"
PCB = os.path.join(ROOT, f"{PROJECT}.kicad_pcb")
NET = os.path.join(ROOT, "build", f"{PROJECT}.net")
DSN = os.path.join(ROOT, "build", f"{PROJECT}.dsn")
SES = os.path.join(ROOT, "build", f"{PROJECT}.ses")
DRC = os.path.join(ROOT, "build", "drc.rpt")
FPDIR = os.environ.get("KICAD_FP_DIR", "/usr/share/kicad/footprints")
LOCAL = {"rmx": os.path.join(ROOT, "kicad", "rmx.pretty")}

W, H = 100.0, 100.0
OX, OY = 50.0, 50.0
GAP = 0.9
STEP = 1.27

POWER = {"VDC", "+12V", "-12V", "+3V3", "+3.3VA"}
GROUND = "GND"

# zone dei blocchi (x0, y0, x1, y1); possono sovrapporsi, decide chi arriva prima
REGION = {
    1: (40.0, 28.0, 100.0, 92.0),
    2: (0.0, 0.0, 64.0, 74.0),
    3: (0.0, 0.0, 64.0, 74.0),
    4: (0.0, 0.0, 40.0, 50.0),
    9: (58.0, 30.0, 100.0, 80.0),
}
FIXED = {}
DECOUPLE = {}


def block_of(ref):
    m = re.match(r"[A-Z]+(\d)\d\d$", ref)
    return int(m.group(1)) if m else 9


def mm(v):
    return pcbnew.FromMM(v)


def to_mm(v):
    return pcbnew.ToMM(v)


def courtyard(fp):
    bbs = [g.GetBoundingBox() for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_CrtYd]
    if not bbs:
        return fp.GetBoundingBox(False, False)
    bb = bbs[0]
    for o in bbs[1:]:
        bb.Merge(o)
    return bb


def read_netlist():
    root = parse(open(NET, encoding="utf-8").read())
    comps = {}
    for c in find(first(root, "components"), "comp"):
        ref = first(c, "ref")[1]
        comps[ref] = dict(value=first(c, "value")[1], fp=first(c, "footprint")[1],
                          uuid=first(c, "tstamps")[1], pins={})
    for net in find(first(root, "nets"), "net"):
        name = first(net, "name")[1].lstrip("/")
        if name.startswith("unconnected-"):
            continue
        for node in find(net, "node"):
            comps[first(node, "ref")[1]]["pins"][first(node, "pin")[1]] = name
    return comps


def setup_rules(board):
    ds = board.GetDesignSettings()
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetTrackWidth(mm(0.25))
    nc.SetClearance(mm(0.2))          # le piazzole del DFM sono a 0,2 mm l'una dall'altra
    nc.SetViaDiameter(mm(0.8))
    nc.SetViaDrill(mm(0.4))
    ds.m_MinClearance = mm(0.2)
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_CopperEdgeClearance = mm(0.4)
    ds.m_HoleClearance = mm(0.25)
    ds.m_MinResolvedSpokes = 1


def outline(board):
    pts = [(0, 0), (W, 0), (W, H), (0, H)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 4]
        s.SetStart(pcbnew.VECTOR2I(mm(OX + x1), mm(OY + y1)))
        s.SetEnd(pcbnew.VECTOR2I(mm(OX + x2), mm(OY + y2)))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)


def edge_keepout(board, width=1.0):
    strips = [(0, 0, W, width), (0, H - width, W, H), (0, 0, width, H), (W - width, 0, W, H)]
    layers = pcbnew.LSET()
    layers.AddLayer(pcbnew.F_Cu)
    layers.AddLayer(pcbnew.B_Cu)
    for x0, y0, x1, y1 in strips:
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowCopperPour(False)
        z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(layers)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            ol.Append(mm(OX + x), mm(OY + y))
        board.Add(z)


def add_text(board, text, x, y, size=1.5, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pcbnew.VECTOR2I(mm(OX + x), mm(OY + y)))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * 0.15))
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)


class Shape:
    def __init__(self, fp, rot):
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        fp.SetOrientationDegrees(rot)
        bb = courtyard(fp)
        self.x0, self.y0 = to_mm(bb.GetLeft()) - GAP, to_mm(bb.GetTop()) - GAP
        self.x1, self.y1 = to_mm(bb.GetRight()) + GAP, to_mm(bb.GetBottom()) + GAP
        self.pads = [(p.GetNumber(), to_mm(p.GetPosition().x), to_mm(p.GetPosition().y))
                     for p in fp.Pads()]


class Placer:
    def __init__(self, comps, fps):
        self.comps, self.fps = comps, fps
        self.cells = {}
        self.pos = {}
        self.netpads = {}
        self.shapes = {ref: {r: Shape(fp, r) for r in (0, 90, 180, 270)} for ref, fp in fps.items()}

    def _cells(self, sh, x, y):
        i0, i1 = math.floor((x + sh.x0) / STEP), math.ceil((x + sh.x1) / STEP)
        j0, j1 = math.floor((y + sh.y0) / STEP), math.ceil((y + sh.y1) / STEP)
        return [(i, j) for i in range(i0, i1) for j in range(j0, j1)]

    def fits(self, ref, x, y, rot, region=True):
        sh = self.shapes[ref][rot]
        x0, y0, x1, y1 = REGION[block_of(ref)] if region and ref not in FIXED else (0.0, 0.0, W, H)
        x0, y0, x1, y1 = max(x0, 1.0), max(y0, 1.0), min(x1, W - 1.0), min(y1, H - 1.0)
        if x + sh.x0 + GAP < x0 or y + sh.y0 + GAP < y0 or x + sh.x1 - GAP > x1 or y + sh.y1 - GAP > y1:
            return False
        return not any(c in self.cells for c in self._cells(sh, x, y))

    def put(self, ref, x, y, rot):
        sh = self.shapes[ref][rot]
        for c in self._cells(sh, x, y):
            self.cells[c] = ref
        self.pos[ref] = (x, y, rot)
        for num, px, py in sh.pads:
            net = self.comps[ref]["pins"].get(num)
            if net:
                self.netpads.setdefault(net, {}).setdefault(ref, []).append((x + px, y + py))

    def remove(self, ref):
        x, y, rot = self.pos.pop(ref)
        for c in self._cells(self.shapes[ref][rot], x, y):
            self.cells.pop(c, None)
        for pads in self.netpads.values():
            pads.pop(ref, None)

    def net_weight(self, net):
        if net == GROUND:
            return 0.0
        if net in POWER:
            return 0.15
        return 1.0

    def cost(self, ref, x, y, rot):
        sh = self.shapes[ref][rot]
        total = 0.0
        bynet = {}
        for num, px, py in sh.pads:
            net = self.comps[ref]["pins"].get(num)
            if net:
                bynet.setdefault(net, []).append((x + px, y + py))
        for net, mine in bynet.items():
            w = self.net_weight(net)
            if not w:
                continue
            others = [p for r, ps in self.netpads.get(net, {}).items() if r != ref for p in ps]
            if not others:
                continue
            pts = mine + others
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            total += w * ((max(xs) - min(xs)) + (max(ys) - min(ys)))
        if ref in DECOUPLE:
            ic, pin = DECOUPLE[ref]
            target = self.netpads.get(self.comps[ic]["pins"][pin], {}).get(ic, [])
            if target:
                tx, ty = target[0]
                total += 4 * min(math.hypot(px - tx, py - ty) for px, py in bynet.get(
                    self.comps[ic]["pins"][pin], [(x, y)]))
        return total

    def anchor(self, ref):
        pts = []
        for num, net in self.comps[ref]["pins"].items():
            if self.net_weight(net) < 1 and ref not in DECOUPLE:
                continue
            for r, ps in self.netpads.get(net, {}).items():
                if r != ref:
                    pts += ps
        if ref in DECOUPLE:
            ic, pin = DECOUPLE[ref]
            pts = self.netpads[self.comps[ic]["pins"][pin]][ic]
        if not pts:
            x0, y0, x1, y1 = REGION[block_of(ref)]
            return (x0 + x1) / 2, (y0 + y1) / 2
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)

    def best(self, ref, radius=20.0):
        ax, ay = self.anchor(ref)
        x0, y0, x1, y1 = REGION[block_of(ref)]
        ax, ay = min(max(ax, x0), x1), min(max(ay, y0), y1)
        best, r, region = None, radius, True
        while best is None:
            n = int(r / STEP)
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    x = round((ax + i * STEP) / STEP) * STEP
                    y = round((ay + j * STEP) / STEP) * STEP
                    for rot in (0, 90, 180, 270):
                        if not self.fits(ref, x, y, rot, region):
                            continue
                        c = self.cost(ref, x, y, rot) + 0.01 * math.hypot(x - ax, y - ay)
                        if best is None or c < best[0]:
                            best = (c, x, y, rot)
            r *= 1.6
            if r > 120 and region:
                print(f"  {ref}: zona piena, cerco in tutta la scheda")
                region, r = False, radius
            elif r > 300:
                raise RuntimeError(f"nessuna posizione per {ref}")
        return best

    def free_rect(self, w, h, near=None):
        """Rettangolo libero più vicino a near (centro scheda se None), in mm dall'angolo."""
        nx, ny = near or (W / 2, H / 2)
        best = None
        for i in range(int(2 / STEP), int((W - w - 2) / STEP)):
            for j in range(int(2 / STEP), int((H - h - 2) / STEP)):
                cx, cy = i * STEP + w / 2, j * STEP + h / 2
                d = math.hypot(cx - nx, cy - ny)
                if best and d >= best[0]:
                    continue
                cells = [(a, b) for a in range(i, i + int(w / STEP) + 1)
                         for b in range(j, j + int(h / STEP) + 1)]
                if not any(c in self.cells for c in cells):
                    best = (d, cx, cy)
        return best[1:] if best else None

    def connectivity(self, ref):
        n = 0
        for net in self.comps[ref]["pins"].values():
            if self.net_weight(net) >= 1 or ref in DECOUPLE:
                n += sum(len(v) for r, v in self.netpads.get(net, {}).items() if r != ref)
        return n

    def run(self, movable, passes=1):
        todo = set(movable)
        while todo:
            ref = max(sorted(todo), key=self.connectivity)
            _, x, y, rot = self.best(ref)
            self.put(ref, x, y, rot)
            todo.remove(ref)
        for _ in range(passes):
            for ref in sorted(movable):
                self.remove(ref)
                _, x, y, rot = self.best(ref)
                self.put(ref, x, y, rot)


def fix_at(fps, ref, rot, left=None, right=None, top=None, bottom=None):
    """Fissa ref con il cortile allineato ai bordi indicati (mm dalla scheda)."""
    sh = Shape(fps[ref], rot)
    x0, x1, y0, y1 = sh.x0 + GAP, sh.x1 - GAP, sh.y0 + GAP, sh.y1 - GAP
    x = left - x0 if left is not None else right - x1
    y = top - y0 if top is not None else bottom - y1
    FIXED[ref] = (round(x, 3), round(y, 3), rot)


def fixed_parts(fps):
    fix_at(fps, "U101", 0, right=W - 0.2, top=6.0)                 # USB sul bordo destro
    fix_at(fps, "J901", 270, right=W - 1.0, top=44.5)              # 12 V dalla presa del retro
    fix_at(fps, "J101", 90, left=(W - (Shape(fps["J101"], 90).x1 - Shape(fps["J101"], 90).x0 - 2 * GAP)) / 2,
           bottom=H - 1.5)
    fix_at(fps, "J201", 90, left=1.0, top=8.0)
    fix_at(fps, "J301", 90, left=1.0, top=26.0)
    for i, (x, y) in enumerate([(3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5), (W - 3.5, 39.5)], 1):
        FIXED[f"H{i}"] = (x, y, 0)


def is_decap(c):
    nets = set(c["pins"].values())
    return c["value"] == "100nF" and len(nets) == 2 and "GND" in nets and nets & POWER


def assign_decoupling(comps, decaps):
    pins = []
    for ref, c in comps.items():
        if c["fp"].startswith("Package_DIP") or ref == "U101":
            for num, net in c["pins"].items():
                if net in POWER:
                    pins.append((ref, num, net))
    used = set()
    for d in sorted(decaps):
        rail = (set(comps[d]["pins"].values()) & POWER).pop()
        cand = [(r, n) for r, n, net in pins if net == rail and (r, n) not in used and block_of(r) == block_of(d)]
        cand = cand or [(r, n) for r, n, net in pins if net == rail and (r, n) not in used]
        if cand:
            used.add(cand[0])
            DECOUPLE[d] = cand[0]


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = LOCAL.get(lib, os.path.join(FPDIR, f"{lib}.pretty"))
    fp = pcbnew.FootprintLoad(path, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


# Uscite tracciate a mano prima di Freerouting. Le piazzole centrali della fila alta del
# gruppo E del DFM (E6-E8, D3-D5) restano chiuse se lasciate al router: escono verso
# il bordo su corsie a 1,2 mm e corrono a sinistra fino a un via, tutte allineate a x = E6 - 6,5 mm.
# piazzola: (salita in mm, corsa a sinistra in mm)
ESCAPES = {("U101", "E6"): (1.2, 6.5), ("U101", "E7"): (2.4, 7.77), ("U101", "E8"): (3.6, 9.04)}


def pre_route(board, fps):
    for (ref, num), (up, left) in ESCAPES.items():
        steps = [(0.0, -up), (-left, 0.0)]
        pad = [p for p in fps[ref].Pads() if p.GetNumber() == num][0]
        pt = pad.GetPosition()
        for dx, dy in steps:
            nxt = pcbnew.VECTOR2I(pt.x + mm(dx), pt.y + mm(dy))
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pt)
            t.SetEnd(nxt)
            t.SetWidth(mm(0.25))
            t.SetLayer(pcbnew.F_Cu)
            t.SetNetCode(pad.GetNetCode())
            board.Add(t)
            pt = nxt
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(pt)
        via.SetWidth(mm(0.8))
        via.SetDrill(mm(0.4))
        via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        via.SetNetCode(pad.GetNetCode())
        board.Add(via)


def place():
    comps = read_netlist()
    board = pcbnew.NewBoard(PCB)
    setup_rules(board)
    nets = {}
    for c in comps.values():
        for n in c["pins"].values():
            if n not in nets:
                nets[n] = pcbnew.NETINFO_ITEM(board, n)
                board.Add(nets[n])
    fps = {}
    for ref, c in sorted(comps.items()):
        fp = load_fp(c["fp"])
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH(f"/{c['uuid']}"))
        if ref.startswith("H"):
            fp.Reference().SetVisible(False)
            fp.Value().SetVisible(False)
        for pad in fp.Pads():
            n = c["pins"].get(pad.GetNumber())
            if n:
                pad.SetNet(nets[n])
        fps[ref] = fp

    fixed_parts(fps)
    placer = Placer(comps, fps)
    for ref, (x, y, rot) in FIXED.items():
        placer.put(ref, x, y, rot)
    # nome dei connettori audio subito sotto ciascuno: spazio riservato prima del piazzamento
    labels = []
    for ref, label in (("J201", "FX SEND IN"), ("J301", "FX RETURN OUT")):
        x, y, rot = FIXED[ref]
        w = len(label) * 0.9 + 1
        lx, ly = 1.0 + w / 2, y + Shape(fps[ref], rot).y1 + 0.2
        box = types.SimpleNamespace(x0=-w / 2, x1=w / 2, y0=-1.0, y1=1.0)
        for c in placer._cells(box, lx, ly):
            placer.cells[c] = "TXT"
        labels.append((lx, ly, label))
    decaps = [r for r, c in comps.items() if is_decap(c)]
    placer.run([r for r in comps if r not in FIXED and r not in decaps])
    assign_decoupling(comps, decaps)
    placer.run(decaps, passes=0)

    for ref, fp in fps.items():
        x, y, rot = placer.pos[ref]
        fp.SetPosition(pcbnew.VECTOR2I(mm(OX + x), mm(OY + y)))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)

    outline(board)
    edge_keepout(board)
    pre_route(board, fps)
    spot = placer.free_rect(30, 6)
    if spot:
        add_text(board, "RMX PaT - scheda base v0.1", spot[0], spot[1] - 1.3, 1.3, pcbnew.B_SilkS)
        add_text(board, "Daisy Seed2 DFM, 2026", spot[0], spot[1] + 1.3, 1.1, pcbnew.B_SilkS)
    for x, y, label in labels:
        add_text(board, label, x, y, 1.0)
    board.BuildConnectivity()
    pcbnew.SaveBoard(PCB, board)
    ok = pcbnew.ExportSpecctraDSN(board, DSN)
    print(f"piazzati {len(fps)} componenti; DSN esportato: {ok}")


def remove_dangling(board):
    items = list(board.GetTracks())
    vias = [t for t in items if t.GetClass() == "PCB_VIA"]
    pads = [p for fp in board.GetFootprints() for p in fp.Pads()]
    segs = []
    for t in items:
        if t.GetClass() != "PCB_TRACK":
            continue
        layer, net = t.GetLayer(), t.GetNetCode()
        ends = []
        for pt in (t.GetStart(), t.GetEnd()):
            anchored = any(v.GetNetCode() == net and v.HitTest(pt) for v in vias) or any(
                p.GetNetCode() == net and p.IsOnLayer(layer) and p.HitTest(pt) for p in pads)
            ends.append(((layer, pt.x, pt.y), anchored))
        segs.append((t, ends))
    alive, seen, dead = [], set(), []
    for t, ends in segs:
        key = (ends[0][0], ends[1][0]) if ends[0][0] <= ends[1][0] else (ends[1][0], ends[0][0])
        if ends[0][0] == ends[1][0] or key in seen:
            dead.append(t)
        else:
            seen.add(key)
            alive.append((t, ends))
    while True:
        count = {}
        for _, ends in alive:
            for k, _ in ends:
                count[k] = count.get(k, 0) + 1
        free = [(t, e) for t, e in alive if any(not a and count[k] == 1 for k, a in e)]
        if not free:
            break
        dead += [t for t, _ in free]
        gone = {id(t) for t, _ in free}
        alive = [s for s in alive if id(s[0]) not in gone]
    for t in dead:
        board.Remove(t)
    return len(dead)


def tidy_refs(board):
    edge = pcbnew.BOX2I(pcbnew.VECTOR2I(mm(OX + 0.5), mm(OY + 0.5)), pcbnew.VECTOR2I(mm(W - 1), mm(H - 1)))
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            bb.Inflate(mm(0.25))
            pads.append(bb)
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() != "PCB_TEXT" and g.GetClass() != "FP_TEXT":
                bb = g.GetBoundingBox()
                bb.Inflate(mm(0.2))
                pads.append(bb)
    taken, moved = [], 0

    def clash(bb):
        return not edge.Contains(bb) or any(bb.Intersects(o) for o in taken + pads)

    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.Reference()
        if not ref.IsVisible() or not clash(ref.GetBoundingBox()):
            taken.append(ref.GetBoundingBox())
            continue
        orig = (ref.GetPosition(), ref.GetTextAngleDegrees(), ref.GetTextSize(), ref.GetTextThickness())
        ref.SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
        ref.SetTextThickness(mm(0.15))
        ref.SetTextAngleDegrees(0)
        cy = courtyard(fp)
        cx, cyy = cy.GetCenter().x, cy.GetCenter().y
        # dentro il corpo, sopra, sotto, ai lati (anche in verticale), poi scostati di 1,5 mm
        base = [(cx, cyy, 0), (cx, cyy, 90),
                (cx, cy.GetTop() - mm(0.7), 0), (cx, cy.GetBottom() + mm(0.7), 0),
                (cy.GetLeft() - mm(2.3), cyy, 0), (cy.GetRight() + mm(2.3), cyy, 0),
                (cy.GetLeft() - mm(0.7), cyy, 90), (cy.GetRight() + mm(0.7), cyy, 90)]
        candidates = list(base)
        for d in (1.5, -1.5, 3.0, -3.0):
            candidates += [(x + (mm(d) if a == 0 else 0), y + (mm(d) if a == 90 else 0), a) for x, y, a in base[2:]]
        for x, y, a in candidates:
            ref.SetTextAngleDegrees(a)
            ref.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
            if not clash(ref.GetBoundingBox()):
                moved += 1
                break
        else:
            ref.SetPosition(orig[0])
            ref.SetTextAngleDegrees(orig[1])
            ref.SetTextSize(orig[2])
            ref.SetTextThickness(orig[3])
            ref.SetLayer(pcbnew.F_Fab)
            continue
        taken.append(ref.GetBoundingBox())
    return moved


def import_ses(board, path):
    """Legge le piste del file SES di Freerouting e le aggiunge alla scheda.

    In KiCad 7 pcbnew.ImportSpecctraSES funziona solo dentro l'editor, quindi il file
    si legge qui: coordinate in decimi di micron, asse Y invertito.
    """
    ses = parse(open(path, encoding="utf-8").read())
    routes = first(ses, "routes")
    res = first(routes, "resolution")
    scale = {"um": 1000, "mil": 25400, "mm": 1e6}[res[1]] / float(res[2])   # nm per unità
    layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    codes = {str(name): ni.GetNetCode() for name, ni in board.GetNetsByName().items()}
    # le uscite tracciate prima del router sono già sulla scheda e tornano anche nel SES
    have = set()
    for t in board.GetTracks():
        a, b = t.GetStart(), t.GetEnd()
        have.add((round(a.x, -4), round(a.y, -4), round(b.x, -4), round(b.y, -4)))
        have.add((round(b.x, -4), round(b.y, -4), round(a.x, -4), round(a.y, -4)))
        if t.GetClass() == "PCB_VIA":
            have.add((round(a.x, -4), round(a.y, -4)))
    count = 0
    for net in find(first(routes, "network_out"), "net"):
        code = codes[str(net[1])]
        for w in find(net, "wire"):
            p = first(w, "path")
            layer, width = layers[p[1]], int(float(p[2]) * scale)
            pts = [pcbnew.VECTOR2I(int(float(p[i]) * scale), int(-float(p[i + 1]) * scale))
                   for i in range(3, len(p) - 1, 2)]
            for a, b in zip(pts, pts[1:]):
                if (round(a.x, -4), round(a.y, -4), round(b.x, -4), round(b.y, -4)) in have:
                    continue
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(a)
                t.SetEnd(b)
                t.SetWidth(width)
                t.SetLayer(layer)
                t.SetNetCode(code)
                board.Add(t)
                count += 1
        for v in find(net, "via"):
            m = re.search(r"_(\d+):(\d+)_um", str(v[1]))
            pos = pcbnew.VECTOR2I(int(float(v[2]) * scale), int(-float(v[3]) * scale))
            if (round(pos.x, -4), round(pos.y, -4)) in have:
                continue
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pos)
            via.SetWidth(int(m.group(1)) * 1000)
            via.SetDrill(int(m.group(2)) * 1000)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            via.SetNetCode(code)
            board.Add(via)
            count += 1
    board.BuildConnectivity()
    return count


def patch_open(board):
    """Chiude con maze.py i collegamenti rimasti aperti dopo Freerouting (la massa la fa il piano)."""
    import maze
    nc = board.GetDesignSettings().m_NetSettings.m_DefaultNetClass
    edge_mm = 1.0 + 0.4

    def inside(x, y, r):
        return (OX + edge_mm + r <= x <= OX + W - edge_mm - r) and (OY + edge_mm + r <= y <= OY + H - edge_mm - r)
    grid = maze.Grid(board, OX, OY, OX + W, OY + H, to_mm(nc.GetTrackWidth()),
                     to_mm(nc.GetClearance()), to_mm(nc.GetViaDiameter()), inside)
    gnd = board.FindNet(GROUND).GetNetCode()
    for name, ni in board.GetNetsByName().items():
        code = ni.GetNetCode()
        if code <= 0 or code == gnd or len(maze.islands(board, code)) < 2:
            continue
        track, via = grid.blocked_maps(code)
        n = maze.route_net(grid, code, track, via)
        print(f"  {name}: chiuso a labirinto con {n} piste e via")


def remove_single_layer_vias(board):
    """Toglie i via che toccano piste di un solo strato (es. le uscite pre-tracciate che il router
    ha poi proseguito sullo stesso lato): non servono e il DRC li segnala come pendenti."""
    tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    gone = 0
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]:
        pos, net = v.GetPosition(), v.GetNetCode()
        layers = {t.GetLayer() for t in tracks if t.GetNetCode() == net and pos in (t.GetStart(), t.GetEnd())}
        if len(layers) == 1:
            board.Remove(v)
            gone += 1
    return gone


def route():
    board = pcbnew.LoadBoard(PCB)
    n = import_ses(board, SES)
    print(f"SES importato: {n} piste e via")
    patch_open(board)
    print(f"spezzoni rimossi: {remove_dangling(board)}")
    print(f"via inutili rimossi: {remove_single_layer_vias(board)}")
    pcbnew.SaveBoard(PCB, board)


def finish():
    board = pcbnew.LoadBoard(PCB)
    for fp in board.GetFootprints():
        if fp.GetValue() == "NE5532":
            for p in fp.Pads():
                if p.GetNetname() == GROUND:
                    p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    print(f"riferimenti spostati: {tidy_refs(board)}")
    gnd = board.FindNet(GROUND)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNetCode(gnd.GetNetCode())
        z.SetLocalClearance(mm(0.4))
        z.SetMinThickness(mm(0.3))
        z.SetThermalReliefGap(mm(0.3))
        z.SetThermalReliefSpokeWidth(mm(0.5))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in ((0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)):
            ol.Append(mm(OX + x), mm(OY + y))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.BuildConnectivity()
    pcbnew.SaveBoard(PCB, board)
    print("piani di massa aggiunti e riempiti")


def silk():
    board = pcbnew.LoadBoard(PCB)
    vias = [t.GetEffectiveShape(pcbnew.F_Cu) for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    silk_layers = (pcbnew.F_SilkS, pcbnew.B_SilkS)
    margin = mm(0.15)
    widened = moved = removed = 0
    dead = []
    for fp in board.GetFootprints():
        for field in (fp.Reference(), fp.Value()):
            if field.GetLayer() in silk_layers and field.IsVisible() and any(
                    field.GetEffectiveShape().Collide(v, margin) for v in vias):
                field.SetLayer(pcbnew.F_Fab)
                moved += 1
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() not in silk_layers or g.GetClass() not in ("PCB_SHAPE", "FP_SHAPE"):
                continue
            if g.GetWidth() < mm(0.15):
                g.SetWidth(mm(0.15))
                widened += 1
            if any(g.GetEffectiveShape().Collide(v, margin) for v in vias):
                dead.append((fp, g))
    for fp, g in dead:
        fp.Remove(g)
        removed += 1
    pcbnew.SaveBoard(PCB, board)
    print(f"serigrafia: {widened} linee a 0,15 mm, {moved} riferimenti su F.Fab, {removed} tratti tolti")


def drc():
    board = pcbnew.LoadBoard(PCB)
    ok = pcbnew.WriteDRCReport(board, DRC, pcbnew.EDA_UNITS_MILLIMETRES, True)
    text = open(DRC, encoding="utf-8").read()
    counts = re.findall(r"\*\* Found (\d+) (DRC violations|unconnected pads|Footprint errors)", text)
    print(f"DRC scritto: {ok}; " + ", ".join(f"{n} {k}" for n, k in counts))


if __name__ == "__main__":
    gc.disable()
    {"place": place, "route": route, "finish": finish, "silk": silk, "drc": drc}[sys.argv[1]]()
