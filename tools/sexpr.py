"""Parser/serializzatore minimale per i file S-expression di KiCad."""
import copy
import re


class Q(str):
    """Stringa che va scritta tra virgolette."""


_TOKEN = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))', re.S)


def parse(text):
    stack, cur = [], []
    pos = 0
    while True:
        m = _TOKEN.match(text, pos)
        if not m or m.end() == pos:
            break
        pos = m.end()
        if m.group(1):
            stack.append(cur)
            cur = []
        elif m.group(2):
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif m.group(3) is not None:
            cur.append(Q(m.group(3).replace('\\"', '"').replace("\\\\", "\\")))
        else:
            cur.append(m.group(4))
    return cur[0]


def dump(node, indent=0):
    if not isinstance(node, list):
        if isinstance(node, Q):
            return '"' + node.replace("\\", "\\\\").replace('"', '\\"') + '"'
        if isinstance(node, float):
            return f"{node:.4f}".rstrip("0").rstrip(".")
        return str(node)
    simple = all(not isinstance(x, list) for x in node)
    if simple or len(node) <= 2 and not any(isinstance(x, list) and len(x) > 3 for x in node):
        return "(" + " ".join(dump(x, indent) for x in node) + ")"
    pad = "\t" * (indent + 1)
    head = []
    rest = list(node)
    while rest and not isinstance(rest[0], list):
        head.append(dump(rest.pop(0), indent))
    body = "\n".join(pad + dump(x, indent + 1) for x in rest)
    return "(" + " ".join(head) + "\n" + body + "\n" + "\t" * indent + ")"


def find(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def first(node, key):
    r = find(node, key)
    return r[0] if r else None


class SymbolLib:
    def __init__(self, path):
        with open(path, encoding="utf-8") as f:
            self.root = parse(f.read())
        self.syms = {s[1]: s for s in find(self.root, "symbol")}

    def flat(self, name):
        sym = self.syms[name]
        ext = first(sym, "extends")
        if not ext:
            return copy.deepcopy(sym)
        parent = self.flat(ext[1])
        child_props = {p[1]: p for p in find(sym, "property")}
        out = [x for x in parent if not (isinstance(x, list) and x and x[0] == "property")]
        out[1] = Q(name)
        props = [copy.deepcopy(child_props.get(p[1], p)) for p in find(parent, "property")]
        props += [copy.deepcopy(p) for k, p in child_props.items()
                  if k not in {pp[1] for pp in props}]
        # proprietà subito dopo il nome/flag, unità dopo
        head = [x for x in out if not (isinstance(x, list) and x and x[0] == "symbol")]
        units = [x for x in out if isinstance(x, list) and x and x[0] == "symbol"]
        for u in units:
            u[1] = Q(re.sub(r"^.*(_\d+_\d+)$", name + r"\1", u[1]))
        return head + props + units


def pins_of(sym):
    """{numero_pin: (unità, x, y, angolo)} per un simbolo già appiattito."""
    out = {}
    for u in find(sym, "symbol"):
        m = re.match(r"^.*_(\d+)_(\d+)$", u[1])
        unit = int(m.group(1))
        for p in find(u, "pin"):
            at = first(p, "at")
            num = first(p, "number")[1]
            out.setdefault(num, []).append((unit, float(at[1]), float(at[2]), float(at[3])))
    return out
