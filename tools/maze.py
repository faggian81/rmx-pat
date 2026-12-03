"""Chiude a labirinto (Lee/A* su griglia, due strati) i collegamenti che Freerouting lascia aperti.

Per ogni rete con più isole di rame, cerca il percorso più corto da un'isola alle altre su una
griglia di 0,2 mm, evitando il rame delle altre reti con il margine delle regole, e lo aggiunge
come piste a 45° e via. Serve per le poche piazzole chiuse che il router automatico abbandona.
"""
import heapq
import math

import pcbnew

STEP = 0.2            # mm
SAFETY = 0.12         # mm in più sul margine: copre il taglio degli spigoli in diagonale


def _mm(v):
    return int(round(v * 1e6))


class Grid:
    def __init__(self, board, x0, y0, x1, y1, width, clearance, via_d, edge):
        self.board, self.width, self.via_d = board, width, via_d
        self.x0, self.y0 = x0, y0
        self.nx, self.ny = int((x1 - x0) / STEP) + 1, int((y1 - y0) / STEP) + 1
        self.clear = clearance
        self.edge = edge
        self.layers = (pcbnew.F_Cu, pcbnew.B_Cu)

    def xy(self, i, j):
        return self.x0 + i * STEP, self.y0 + j * STEP

    def cell(self, x, y):
        return int(round((x - self.x0) / STEP)), int(round((y - self.y0) / STEP))

    def items(self):
        b = self.board
        for p in b.GetPads():
            yield p
        for t in b.GetTracks():
            yield t

    def blocked_maps(self, net):
        """Celle vietate per pista e per via su ciascuno strato, escludendo il rame della rete."""
        half = self.width / 2 + self.clear + SAFETY
        vrad = self.via_d / 2 + self.clear + SAFETY
        track = {L: bytearray(self.nx * self.ny) for L in self.layers}
        via = bytearray(self.nx * self.ny)
        for it in self.items():
            hole = it.GetClass() == "PAD" and it.GetDrillSizeX() > 0
            own = it.GetNetCode() == net
            if own and not hole:
                continue
            bb = it.GetBoundingBox()
            for L in self.layers:
                on = it.IsOnLayer(L)
                if own and not on:
                    continue
                if not on and not hole:
                    continue
                if on and not own:
                    shape, margin = it.GetEffectiveShape(L), None
                else:                                            # foro: margine dal foro
                    shape, margin = it.GetEffectiveHoleShape(), 0.25 - self.clear
                for grid, rad in ((track[L], half), (via, vrad)):
                    if own and grid is track[L]:
                        continue                                  # si può passare sul proprio foro
                    r = rad + (margin or 0)
                    i0, j0 = self.cell(pcbnew.ToMM(bb.GetLeft()) - r, pcbnew.ToMM(bb.GetTop()) - r)
                    i1, j1 = self.cell(pcbnew.ToMM(bb.GetRight()) + r, pcbnew.ToMM(bb.GetBottom()) + r)
                    for i in range(max(i0, 0), min(i1 + 1, self.nx)):
                        for j in range(max(j0, 0), min(j1 + 1, self.ny)):
                            k = j * self.nx + i
                            if grid[k]:
                                continue
                            x, y = self.xy(i, j)
                            if shape.Collide(pcbnew.VECTOR2I(_mm(x), _mm(y)), _mm(r)):
                                grid[k] = 1
        # bordo scheda
        for L in self.layers:
            for i in range(self.nx):
                for j in range(self.ny):
                    x, y = self.xy(i, j)
                    if not self.edge(x, y, self.width / 2):
                        track[L][j * self.nx + i] = 1
                    if L == pcbnew.F_Cu and not self.edge(x, y, self.via_d / 2):
                        via[j * self.nx + i] = 1
        return track, via


def islands(board, net):
    items = [p for p in board.GetPads() if p.GetNetCode() == net]
    items += [t for t in board.GetTracks() if t.GetNetCode() == net]
    parent = list(range(len(items)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            for L in (pcbnew.F_Cu, pcbnew.B_Cu):
                if items[a].IsOnLayer(L) and items[b].IsOnLayer(L) and \
                        items[a].GetEffectiveShape(L).Collide(items[b].GetEffectiveShape(L), 0):
                    parent[find(a)] = find(b)
                    break
    groups = {}
    for i, it in enumerate(items):
        groups.setdefault(find(i), []).append(it)
    return sorted(groups.values(), key=len, reverse=True)


def route_net(grid, net, track, via):
    groups = islands(grid.board, net)
    if len(groups) < 2:
        return 0
    layers = grid.layers
    nx = grid.nx

    def mark(group):
        cells = set()
        for it in group:
            bb = it.GetBoundingBox()
            i0, j0 = grid.cell(pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()))
            i1, j1 = grid.cell(pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
            for li, L in enumerate(layers):
                if not it.IsOnLayer(L):
                    continue
                shape = it.GetEffectiveShape(L)
                for i in range(max(i0, 0), min(i1 + 1, nx)):
                    for j in range(max(j0, 0), min(j1 + 1, grid.ny)):
                        x, y = grid.xy(i, j)
                        if shape.Collide(pcbnew.VECTOR2I(_mm(x), _mm(y)), 0):
                            cells.add((i, j, li))
        return cells
    added = 0
    src = mark(groups[0])
    for g in groups[1:]:
        dst = mark(g)
        path = astar(grid, src, dst, track, via)
        if not path:
            print(f"  rete {net}: nessun percorso")
            continue
        added += commit(grid, net, path)
        src |= dst | set(path)
    return added


def astar(grid, src, dst, track, via):
    nx = grid.nx
    tx = [c[0] for c in dst]
    ty = [c[1] for c in dst]
    cx, cy = sum(tx) / len(tx), sum(ty) / len(ty)

    def h(i, j):
        return math.hypot(i - cx, j - cy) * 0.8
    dirs = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1),
            (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    best = {}
    prev = {}
    pq = []
    for c in src:
        best[c] = 0
        heapq.heappush(pq, (h(c[0], c[1]), 0, c))
    while pq:
        _, g, c = heapq.heappop(pq)
        if g > best.get(c, 1e18):
            continue
        if c in dst and c not in src:
            path = [c]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1]
        i, j, li = c
        moves = []
        for di, dj, cost in dirs:
            ni, nj = i + di, j + dj
            if 0 <= ni < nx and 0 <= nj < grid.ny:
                moves.append(((ni, nj, li), cost))
        moves.append(((i, j, 1 - li), 25))                       # via: costa come 5 mm di pista
        for n, cost in moves:
            ni, nj, nl = n
            k = nj * nx + ni
            free = n in dst or n in src or not track[grid.layers[nl]][k]
            if nl != li and via[k] and n not in dst:
                free = False
            if not free:
                continue
            ng = g + cost
            if ng < best.get(n, 1e18):
                best[n] = ng
                prev[n] = c
                heapq.heappush(pq, (ng + h(ni, nj), ng, n))
    return None


def commit(grid, net, path):
    """Trasforma il percorso in segmenti dritti e via."""
    b = grid.board
    n = 0
    runs, cur = [], [path[0]]
    for c in path[1:]:
        if c[2] != cur[-1][2]:
            runs.append(cur)
            cur = [c]
        else:
            cur.append(c)
    runs.append(cur)
    for r, run in enumerate(runs):
        corners = [run[0]]
        for k in range(1, len(run) - 1):
            d1 = (run[k][0] - run[k - 1][0], run[k][1] - run[k - 1][1])
            d2 = (run[k + 1][0] - run[k][0], run[k + 1][1] - run[k][1])
            if d1 != d2:
                corners.append(run[k])
        if len(run) > 1:
            corners.append(run[-1])
        for a, z in zip(corners, corners[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(*[_mm(v) for v in grid.xy(a[0], a[1])]))
            t.SetEnd(pcbnew.VECTOR2I(*[_mm(v) for v in grid.xy(z[0], z[1])]))
            t.SetWidth(_mm(grid.width))
            t.SetLayer(grid.layers[a[2]])
            t.SetNetCode(net)
            b.Add(t)
            n += 1
        if r + 1 < len(runs):
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(*[_mm(c) for c in grid.xy(run[-1][0], run[-1][1])]))
            v.SetWidth(_mm(grid.via_d))
            v.SetDrill(_mm(0.4))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetNetCode(net)
            b.Add(v)
            n += 1
    return n
