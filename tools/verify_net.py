"""Confronta la netlist esportata da KiCad con netlist.py (connettività per pin)."""
import sys

from netlist import PARTS
from sexpr import find, first, parse


def kicad_conn(path):
    root = parse(open(path, encoding="utf-8").read())
    conn = {}
    for net in find(first(root, "nets"), "net"):
        name = first(net, "name")[1].lstrip("/")
        for node in find(net, "node"):
            conn[(first(node, "ref")[1], first(node, "pin")[1])] = name
    comps = {first(c, "ref")[1]: (first(c, "value")[1], first(c, "footprint")[1])
             for c in find(first(root, "components"), "comp")}
    return conn, comps


def main(path):
    conn, comps = kicad_conn(path)
    errors = []
    for ref, p in PARTS.items():
        if ref not in comps:
            errors.append(f"{ref}: assente")
            continue
        if comps[ref] != (p["value"], p["fp"]):
            errors.append(f"{ref}: {comps[ref]} != {(p['value'], p['fp'])}")
        for pin, net in p["pins"].items():
            got = conn.get((ref, pin))
            if net is None and (got is None or got.startswith("unconnected-")):
                continue                              # pin lasciato apposta non collegato
            if got != net:
                errors.append(f"{ref}.{pin}: {got} != {net}")
    extra = set(comps) - set(PARTS)
    if extra:
        errors.append(f"componenti in più: {sorted(extra)}")
    print("\n".join(errors) or f"OK: {len(PARTS)} componenti, {len(conn)} pin coincidono")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
