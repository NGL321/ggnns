"""polymer: store, build, unroll, run and parse networks as vertices joined by cables.

  Flat   every neuron and every wire (three tables)
  Shape  the compressed form: vertices joined by cables. A vertex is neurons, or another shape.

  unroll(shape) -> Flat        parse(flat) -> Shape        run(flat, inputs, steps) -> values

Rough first version. Matrices follow A[to, from], with the values in a column on the right.
"""
import json
import re
from dataclasses import dataclass, field
import numpy as np

# ---------------------------------------------------------------- 1. store

RESPONSES = {"straight": lambda z: z, "relu": lambda z: np.maximum(z, 0),
             "square": lambda z: z * z, "tanh": np.tanh}


@dataclass
class Flat:
    names: list            # neurons: name, response, push (a weight ID, or -1 for none), top (largest signal)
    response: list
    push: np.ndarray
    top: np.ndarray
    src: np.ndarray        # wires: from, to, weight ID, and whether they carry the previous step's value
    dst: np.ndarray
    wid: np.ndarray
    next: np.ndarray
    weights: np.ndarray    # weights: value, and whether it is fixed (never learned)
    fixed: np.ndarray

    def where(self, name):
        """Positions of the neurons called name or name[...]"""
        hit = [i for i, n in enumerate(self.names) if n == name or n.startswith(name + "[")]
        if not hit:
            raise KeyError(name)
        return np.array(hit)

    def matrix(self, next=False):
        A = np.zeros((len(self.names),) * 2)
        m = self.next == next
        np.add.at(A, (self.dst[m], self.src[m]), self.weights[self.wid[m]])
        return A

    def table(self):
        """The same content in an order that doesn't depend on how it was made."""
        wires = sorted(zip(map(self.names.__getitem__, self.src), map(self.names.__getitem__, self.dst),
                           self.wid.tolist(), self.next.tolist()))
        neurons = sorted(zip(self.names, self.response, self.push.tolist(), self.top.tolist()))
        return neurons, wires, self.weights.tolist(), self.fixed.tolist()

    def __eq__(self, other):
        return self.table() == other.table()

    def save(self, path):
        d = {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in vars(self).items()}
        json.dump(d, open(path, "w"))

    @staticmethod
    def load(path):
        d = json.load(open(path))
        kind = dict(push=int, top=float, src=int, dst=int, wid=int, next=bool, weights=float, fixed=bool)
        return Flat(**{k: np.array(v, kind[k]) if k in kind else v for k, v in d.items()})


# ---------------------------------------------------------------- 2. compute

def run(flat, inputs, steps=1, start=None):
    """Values after each step, one row per step. inputs: {name: values}, held, or a list with one dict per step."""
    n, w = len(flat.names), flat.weights[flat.wid]
    b = np.where(flat.push >= 0, flat.weights[flat.push], 0.0)
    now, nxt = np.flatnonzero(~flat.next), np.flatnonzero(flat.next)
    level = _levels(n, flat.src[now], flat.dst[now])
    by_level = [now[level[flat.dst[now]] == k] for k in range(level.max() + 1)]
    kinds = {r: np.array([x == r for x in flat.response]) for r in set(flat.response)}
    at = lambda t: inputs[t] if isinstance(inputs, list) else inputs
    place = lambda t: {k: flat.where(k) for k in at(t)}

    def clamp(x, t):
        for k, i in place(t).items():
            x[i] = np.ravel(at(t)[k])

    x = np.zeros(n) if start is None else np.array(start, float)
    clamp(x, 0)
    out = []
    for t in range(steps):
        z = b + np.bincount(flat.dst[nxt], w[nxt] * x[flat.src[nxt]], n)
        x = np.zeros(n)
        for k, e in enumerate(by_level):                       # "now" wires settle in order
            z += np.bincount(flat.dst[e], w[e] * x[flat.src[e]], n)
            for r, m in kinds.items():
                m = m & (level == k)
                x[m] = RESPONSES[r](z[m])
            clamp(x, t)
        out.append(x)
    return np.array(out)


def _levels(n, src, dst):
    level = np.zeros(n, int)
    for _ in range(n + 1):
        new = level.copy()
        np.maximum.at(new, dst, level[src] + 1)
        if (new == level).all():
            return level
        level = new
    raise ValueError("the 'now' wires form a loop; mark one of them next=True")


# ---------------------------------------------------------------- 3. shapes: rules, cables, vertices, builder

@dataclass(frozen=True)
class Rule:
    """How one axis of a cable is wired. wires() gives (to, from, which number) and how many numbers there are."""
    kind: str
    k: int = 0
    stride: int = 1
    pad: int = 0

    def wires(self, n_in, n_out):
        if self.kind in ("full", "all"):                       # everyone to everyone: own numbers, or one shared
            to, fr = map(np.ravel, np.mgrid[:n_out, :n_in])
            return (to, fr, to * n_in + fr, n_in * n_out) if self.kind == "full" else (to, fr, 0 * to, 1)
        if self.kind in ("each", "copy"):                      # one to one: own numbers, or one shared
            assert n_in == n_out, f"{self} needs equal sizes, got {n_in} and {n_out}"
            i = np.arange(n_in)
            return (i, i, i, n_in) if self.kind == "each" else (i, i, 0 * i, 1)
        if self.kind == "pick":                                # one sender each: every stride-th, starting at k
            to = np.arange(n_out)
            fr = to * self.stride + self.k
            ok = (fr >= 0) & (fr < n_in)
            return to[ok], fr[ok], 0 * to[ok], 1
        assert self.size(n_in) == n_out, f"{self} turns {n_in} into {self.size(n_in)}, not {n_out}"
        to, d = map(np.ravel, np.mgrid[:n_out, :self.k])       # a window that slides along
        fr = to * self.stride - self.pad + d
        ok = (fr >= 0) & (fr < n_in)
        return to[ok], fr[ok], d[ok], self.k

    def size(self, n_in):
        return (n_in + 2 * self.pad - self.k) // self.stride + 1

    def __str__(self):
        if self.kind == "pick":
            return f"pick every {self.stride} from {self.k}"
        if self.kind != "slide":
            return self.kind
        return f"slide {self.k}" + (f" by {self.stride}" if self.stride > 1 else "") + (f" pad {self.pad}" if self.pad else "")


full, every, each, copy = Rule("full"), Rule("all"), Rule("each"), Rule("copy")


def slide(k, stride=1, pad=0):
    return Rule("slide", k, stride, pad)


def pick(stride, start=0):
    return Rule("pick", start, stride)


def _product(axes):
    """Combine one rule per axis into flat (to, from, number)."""
    to, fr, ix, count = np.zeros(1, int), np.zeros(1, int), np.zeros(1, int), 1
    for n_in, n_out, rule in axes:
        t, f, i, c = rule.wires(n_in, n_out)
        to, fr, ix = [np.add.outer(a * m, b).ravel() for a, m, b in ((to, n_out, t), (fr, n_in, f), (ix, c, i))]
        count *= c
    return to, fr, ix, count


@dataclass
class Ref:
    path: tuple
    size: tuple


@dataclass
class Cable:
    src: tuple
    dst: tuple
    axes: list             # one (n_in, n_out, rule) per axis
    next: bool = False
    fixed: object = None   # numbers that are never learned
    ids: object = None     # set by parse: the original weight IDs
    wires: object = None   # set by parse when no rule fits: an explicit list


@dataclass
class Vertex:
    size: tuple
    response: str = "straight"
    push: object = None    # None, "each", "first" (one per first axis), or a fixed number
    top: float = 1.0
    open: bool = False
    inside: object = None  # another Shape
    copies: int = 0
    own: bool = False      # do copies have their own weights?
    plugs: dict = field(default_factory=dict)
    weights_from: object = None
    like: object = None    # set by parse: names, push IDs and tops of the original neurons
    says: str = ""


class Part:
    """What add() returns: part.y is the end called y."""
    def __init__(self, name, shape, copies):
        for k, v in shape.verts.items():
            if v.inside is None:
                setattr(self, k, Ref((name, k), ((copies,) if copies else ()) + v.size))


class Shape:
    """The builder. Every method that makes a vertex returns something you can run a cable to or from."""
    def __init__(self, name):
        self.name, self.verts, self.cables = name, {}, []

    def _new(self, name, v):
        assert name not in self.verts, f"{name} is already used in {self.name}"
        self.verts[name] = v
        return Ref((name,), v.size)

    def open(self, name, *size, top=1.0):
        """An open end: a name for whatever gets plugged in. Left unplugged, it is a row of straight neurons."""
        return self._new(name, Vertex(size, top=top, open=True))

    def neurons(self, name, *size, response="straight", push=None, top=1.0):
        return self._new(name, Vertex(size, response, push, top))

    def add(self, name, shape, copies=0, own=False, weights_from=None, **plugs):
        """Put a saved shape inside this one. plugs: end=ref shares neurons. weights_from: a ref that sets its weights."""
        for k, r in plugs.items():
            want = ((copies,) if copies else ()) + shape.verts[k].size
            assert r.size == want, f"{name}.{k} is {want}, but {'.'.join(r.path)} is {r.size}"
        if weights_from:
            need = count(shape)["learned"]
            assert np.prod(weights_from.size) == need, f"{name} needs {need} weights, got {weights_from.size}"
        self._new(name, Vertex((copies,) if copies else (), inside=shape, copies=copies, own=own,
                               plugs=plugs, weights_from=weights_from))
        return Part(name, shape, copies)

    def cable(self, src, dst, *rules, next=False, fixed=None):
        a, b = src.size or (1,), dst.size or (1,)
        rules = rules or (full,)
        if len(rules) == 1 and (len(a) != 1 or len(b) != 1):
            if rules[0] is full or len(a) != len(b):           # one "full" ignores the axes
                a, b = (int(np.prod(a)),), (int(np.prod(b)),)
            else:
                rules = rules * len(a)
        assert len(a) == len(b) == len(rules), f"{a} -> {b} needs one rule per axis, got {len(rules)}"
        c = Cable(src.path, dst.path, list(zip(a, b, rules)), next, fixed)
        for ax in c.axes:
            ax[2].wires(*ax[:2])                               # complain now, not at unroll
        self.cables.append(c)
        return dst

    def low_rank(self, src, dst, rank):
        """Two full cables through a small straight vertex."""
        mid = self.neurons(f"{src.path[-1]}_to_{dst.path[-1]}", rank)
        self.cable(src, mid)
        return self.cable(mid, dst)

    def __str__(self):
        return describe(self)


# ---------------------------------------------------------------- 4. unroll, count, describe

def unroll(shape, seed=0):
    """Every neuron and every wire. Learned weights start random."""
    rng = np.random.default_rng(seed)
    names, resp, push, top = [], [], [], []
    wires, weights, fixed = [], [], []                         # wires: arrays (src, dst, wid, next)

    def new_weights(values, is_fixed):
        ids = np.arange(len(weights), len(weights) + len(values))
        weights.extend(values)
        fixed.extend([is_fixed] * len(values))
        return ids

    def new_neurons(prefix, size, response, tops=1.0):
        n = int(np.prod(size)) if size else 1
        ids = np.arange(len(names), len(names) + n)
        names.extend(prefix + (f"[{','.join(map(str, i))}]" if size else "") for i in np.ndindex(*size))
        resp.extend([response] * n)
        push.extend([-1] * n)
        top.extend([tops] * n)
        return ids.reshape(size)

    def wire(src, dst, wid, nxt):
        wires.append(np.broadcast_arrays(src, dst, wid, nxt))

    def product(u, u_next, v, w):
        """v hears u times w, both neurons. Built from two squaring neurons: uw = ((u+w)^2 - (u-w)^2) / 4"""
        one, minus, quarter, less = new_weights([1.0, -1.0, 0.25, -0.25], True)
        for tag, sign, back in (("sum", one, quarter), ("diff", minus, less)):
            p = new_neurons(f"product{len(names)}.{tag}", u.shape, "square")
            wire(u, p, one, u_next)
            wire(w, p, sign, False)
            wire(p, v, back, False)

    def place(s, prefix, plugs, take):
        at = {}

        def find(path):
            here = at
            for p in path:
                here = here[p]
            return here

        for name, v in s.verts.items():
            if v.inside is not None:
                src = {k: find(r.path) for k, r in v.plugs.items()}
                get = take
                if v.weights_from is not None:
                    get = _from_neurons(find(v.weights_from.path).ravel())
                if not v.copies:
                    at[name] = place(v.inside, f"{prefix}{name}.", src, get)
                    continue
                parts, log = [], []
                for i in range(v.copies):
                    g = get if v.own else (_recording(get, log) if i == 0 else _replay(log))
                    parts.append(place(v.inside, f"{prefix}{name}{i}.", {k: a[i] for k, a in src.items()}, g))
                at[name] = {k: np.stack([p[k] for p in parts]) for k in parts[0] if not isinstance(parts[0][k], dict)}
            elif v.open and name in plugs:
                at[name] = plugs[name]
            else:
                ids = at[name] = new_neurons(prefix + name, v.size, v.response, v.top)
                flat_ids = ids.ravel()
                if isinstance(v.push, (int, float)):
                    for i in flat_ids:
                        push[i] = int(new_weights([float(v.push)], True)[0])
                elif v.push:
                    n = len(flat_ids) if v.push == "each" else v.size[0]
                    kind, w = take(n, lambda: np.zeros(n))
                    w = np.repeat(w, len(flat_ids) // n)
                    if kind == "neurons":
                        wire(w, flat_ids, new_weights([1.0], True)[0], False)
                    else:
                        for i, x in zip(flat_ids, w):
                            push[i] = int(x)
        for c in s.cables:
            to, fr, ix, n = _product(c.axes)
            u, v = find(c.src).ravel()[fr], find(c.dst).ravel()[to]
            if c.fixed is not None:
                wire(u, v, new_weights(list(np.broadcast_to(np.ravel(c.fixed).astype(float), n)), True)[ix], c.next)
                continue
            spread = np.sqrt(len(to) / np.prod([a[1] for a in c.axes]))
            kind, w = take(n, lambda: rng.normal(size=n) / spread)
            if kind == "neurons":
                product(u, c.next, v, w[ix])
            else:
                wire(u, v, w[ix], c.next)
        return at

    if any(v.like for v in shape.verts.values()):
        return _unparse(shape)
    place(shape, "", {}, lambda n, values: ("weights", new_weights(list(values()), False)))
    e = [np.concatenate([w[i] for w in wires]) if wires else np.zeros(0, int) for i in range(4)]
    return Flat(names, resp, np.array(push), np.array(top, float), e[0], e[1], e[2], e[3].astype(bool),
                np.array(weights, float), np.array(fixed, bool))


def _from_neurons(pool):
    used = [0]

    def take(n, values):
        used[0] += n
        return "neurons", pool[used[0] - n:used[0]]
    return take


def _recording(take, log):
    def f(n, values):
        log.append(take(n, values))
        return log[-1]
    return f


def _replay(log):
    it = iter(log)
    return lambda n, values: next(it)


def count(shape):
    """Sizes without unrolling, so it works for networks far too large to unroll. Products from weights_from aren't included."""
    c = dict(neurons=0, wires=0, learned=0)
    for v in shape.verts.values():
        if v.inside is not None:
            k, m = count(v.inside), max(v.copies, 1)
            plugged = sum(int(np.prod(v.inside.verts[p].size)) for p in v.plugs)
            c["neurons"] += m * (k["neurons"] - plugged)
            c["wires"] += m * k["wires"]
            c["learned"] += 0 if v.weights_from else k["learned"] * (m if v.own else 1)
        else:
            c["neurons"] += int(np.prod(v.size))
            c["learned"] += int(np.prod(v.size)) if v.push == "each" else v.size[0] if v.push == "first" else 0
    for x in shape.cables:
        if x.wires is not None:
            c["wires"] += len(x.wires[0])
            continue
        sizes = [a[2].wires(*a[:2]) for a in x.axes]
        c["wires"] += int(np.prod([len(s[0]) for s in sizes]))
        c["learned"] += 0 if x.fixed is not None else int(np.prod([s[3] for s in sizes]))
    return c


def describe(s, deep=False):
    """One line per vertex and cable. deep=True adds each inner shape once."""
    size = lambda v: "x".join(map(str, v.size)) or "1"
    out = [s.name]
    for k, v in s.verts.items():
        if v.inside is not None:
            n = f"{v.copies} x " if v.copies else ""
            more = [f"{a} = {'.'.join(r.path)}" for a, r in v.plugs.items()]
            more += [f"weights from {'.'.join(v.weights_from.path)}"] if v.weights_from else []
            out.append(f"  {k}: {n}{v.inside.name}" + (f"  ({', '.join(more)})" if more else ""))
        else:
            out.append(f"  {k}: {size(v)}" + (" open" if v.open else f" {v.response}") + (f"  ({v.says})" if v.says else ""))
    for c in s.cables:
        rule = f"{len(c.wires[0])} wires, no rule" if c.wires is not None else ", ".join(str(a[2]) for a in c.axes)
        out.append(f"  {'.'.join(c.src)} -[{rule}]-> {'.'.join(c.dst)}" + (" next" if c.next else "") + (" fixed" if c.fixed is not None else ""))
    if deep:
        todo, seen = [s], {}
        while todo:
            for v in todo.pop(0).verts.values():
                if v.inside is not None and v.inside.name not in seen:
                    seen[v.inside.name] = v.inside
                    todo.append(v.inside)
        out += ["\n" + describe(x) for x in seen.values()]
    return "\n".join(out)


# ---------------------------------------------------------------- 5. parse

def monomers(flat):
    """The names of each listener. A neuron can have several; one that hears nobody is a source."""
    n, w = len(flat.names), flat.weights[flat.wid]
    hears = [[] for _ in range(n)]
    pair = {}
    for u, v, x in zip(flat.src.tolist(), flat.dst.tolist(), w.tolist()):
        hears[v].append((u, x))
        pair[u, v] = pair.get((u, v), 0) + x
    b = np.where(flat.push >= 0, flat.weights[flat.push], 0.0)
    out = []
    for v in range(n):
        others = [(u, x) for u, x in hears[v] if u != v]
        got = ["keeper"] if len(others) < len(hears[v]) else []
        for u, x in others:                                    # a turner: opposite signs, strong enough to go around
            back = pair.get((v, u), 0)
            if x * back < 0 and (pair.get((v, v), 0) - pair.get((u, u), 0)) ** 2 + 4 * pair[u, v] * back < 0:
                got.append("turner")
                break
        if flat.response[v] == "relu" and len(others) > 1:     # a switch: one sender can silence it, or must open it
            loud = sum(x * flat.top[u] for u, x in others if x > 0) + b[v]
            shuts = any(x < 0 and loud + x * flat.top[u] <= 0 < loud for u, x in others)
            opens = b[v] < 0 and any(x > 0 and loud - x * flat.top[u] <= 0 < loud for u, x in others)
            if shuts or opens:
                got.append("switch")
        if "switch" not in got and "turner" not in got and others:
            got.append("mixer" if len(others) > 1 else "relay")
        out.append(tuple(got) or ("source",))
    return out


def parse(flat, name="parsed"):
    """Group neurons that are wired alike, then find the simplest rule for each cable. Never loses anything."""
    group = _groups(flat)
    k = group.max() + 1
    members = [np.flatnonzero(group == g) for g in range(k)]
    spot = np.zeros(len(group), int)
    for m in members:
        spot[m] = np.arange(len(m))
    names = monomers(flat)
    s = Shape(name)
    label = _labels(flat, members)
    for g, m in enumerate(members):
        kinds = [" + ".join(names[i]) for i in m]
        says = ", ".join(f"{kinds.count(x)} {x}" for x in sorted(set(kinds), key=kinds.index))
        s.verts[label[g]] = Vertex((len(m),), flat.response[m[0]], says=says,
                                   like=([flat.names[i] for i in m], flat.push[m], flat.top[m], m))
    s.weights = flat.weights, flat.fixed
    is_fixed = flat.fixed[flat.wid]
    key = np.stack([group[flat.src], group[flat.dst], flat.next, is_fixed], 1).astype(int)
    for (g, h, nxt, fx) in np.unique(key, axis=0) if len(key) else []:
        e = np.flatnonzero((key == (g, h, nxt, fx)).all(1))
        to, fr, w = spot[flat.dst[e]], spot[flat.src[e]], flat.wid[e]
        axes, ids = _find_rule(to, fr, w, len(members[g]), len(members[h]))
        s.cables.append(Cable((label[g],), (label[h],), axes, bool(nxt), True if fx else None, ids,
                              None if axes else (to, fr, w)))
    return s


def _groups(flat):
    """Neurons go together if they respond alike and hear the same groups. A group is also cut where who hears it changes."""
    n = len(flat.names)
    w = np.where(flat.fixed[flat.wid], flat.weights[flat.wid], np.nan)
    tag = [(bool(a), None if np.isnan(b) else float(b)) for a, b in zip(flat.next, w)]
    wires = list(zip(flat.src.tolist(), flat.dst.tolist(), tag))
    color = _number(list(zip(flat.response, flat.push >= 0, flat.top.tolist())))
    while True:
        hears, heard = [set() for _ in range(n)], [set() for _ in range(n)]
        for u, v, t in wires:
            hears[v].add((color[u], t))
            heard[u].add(color[v])
        new = _number([(color[i], frozenset(hears[i])) for i in range(n)])
        if new.max() == color.max():
            keys = [(new[i], None) for i in range(n)]
            for g in range(new.max() + 1):
                m = np.flatnonzero(new == g).tolist()
                by = [frozenset(heard[i]) for i in m]
                for a in range(1, len(m)):                     # a neuron nobody hears stays with its neighbor
                    by[a] = by[a] or by[a - 1]
                runs = 1 + sum(p != q for p, q in zip(by, by[1:]))
                if runs == len(set(by)):                       # cut into whole stretches, never into stripes
                    for a, b in zip(m, by):
                        keys[a] = (new[a], b)
            new = _number(keys)
            if new.max() == color.max():
                return new
        color = new


def _number(keys):
    seen = {}
    return np.array([seen.setdefault(k, len(seen)) for k in keys])


def _labels(flat, members):
    out = []
    for m in members:
        base = flat.names[m[0]].split("[")[0]
        if any(flat.names[i].split("[")[0] != base for i in m):
            base = re.sub(r"\d+", "*", base, count=1)          # cell0.k, cell1.k ... -> cell*.k
        name, i = base, 2
        while name in out:
            name, i = f"{base}#{i}", i + 1
        out.append(name)
    return out


def _find_rule(to, fr, w, n_in, n_out):
    """The simplest rules, over up to three axes, that give exactly these wires with this sharing."""
    order = np.lexsort((fr, to))
    to, fr, w = to[order], fr[order], w[order]
    numbers = len(np.unique(w))

    def fits(axes):
        lens = [a[2].wires(*a[:2]) for a in axes]
        if np.prod([len(x[0]) for x in lens]) != len(w):
            return None
        t, f, i, c = _product(axes)
        if len(np.unique(i)) != numbers:
            return None
        o = np.lexsort((f, t))
        if (t[o] != to).any() or (f[o] != fr).any():
            return None
        ids = np.full(c, -1)
        ids[i[o]] = w
        return ids if (ids[i[o]] == w).all() else None

    for axes in _candidates(n_in, n_out, numbers):
        ids = fits(axes)
        if ids is not None:
            return axes, ids
    return None, None


def _candidates(n_in, n_out, numbers):
    def along(a, b, k_max):
        if a == b:
            yield copy
        yield every                                            # below, stride == k is skipped: that is copies of a small full cable
        for k in range(1, k_max + 1):
            for stride in range(1, 5):
                for pad in range(k // 2 + 1):
                    r = slide(k, stride, pad)
                    if r.size(a) == b and not stride == k > 1:
                        yield r

    if numbers == 1:                                           # one shared number: maybe just a choice of senders
        if n_in == n_out:
            yield [(n_in, n_out, copy)]
        yield from _picks(n_in, n_out)
    one = [copy, each] if n_in == n_out else []
    yield from ([(n_in, n_out, r)] for r in one + [full, every])
    yield from ([(n_in, n_out, r)] for r in along(n_in, n_out, min(n_in, numbers))
                if r.kind == "slide")
    divs = lambda n: [d for d in range(1, n + 1) if n % d == 0]
    for ci in divs(n_in):
        for co in divs(n_out):
            for first, c in ((each, ci), (copy, 1), (full, ci * co), (every, 1)):
                if (first in (each, copy) and ci != co) or numbers % c or (ci == co == 1 and first is not full):
                    continue
                a, b, left = n_in // ci, n_out // co, numbers // c
                if first in (each, copy) and ci > 1 and a * b == left:
                    yield [(ci, co, first), (a, b, full)]      # the same small cable, once per copy
                for r in along(a, b, min(a, left)):
                    if (r.k or 1) == left:
                        yield [(ci, co, first), (a, b, r)]
                x, y, k = round(a ** .5), round(b ** .5), round(left ** .5)
                if x * x == a and y * y == b and k * k == left and a > 1:
                    for r in along(x, y, k):
                        if (r.k or 1) == k:
                            yield [(ci, co, first), (x, y, r), (x, y, r)]


def _picks(n_in, n_out):
    for before in (d for d in range(1, n_out + 1) if n_in % d == 0 and n_out % d == 0):
        for after in (d for d in range(1, n_out // before + 1) if n_in // before % d == 0 and n_out // before % d == 0):
            a, b = n_in // before // after, n_out // before // after
            for stride in range(1, 5):
                for start in range(-2, 4):
                    axes = [(before, before, copy), (a, b, pick(stride, start)), (after, after, copy)]
                    yield [x for x in axes if x[1] > 1 or x[2].kind == "pick"]


def _unparse(s):
    """Unroll a parsed shape. The wires come from the rules; names and weight IDs come from the original."""
    n = sum(v.size[0] for v in s.verts.values())
    names, resp, push, top = [None] * n, [None] * n, np.zeros(n, int), np.zeros(n)
    for v in s.verts.values():
        nm, p, t, at = v.like
        push[at], top[at] = p, t
        for i, x in zip(at, nm):
            names[i], resp[i] = x, v.response
    e = [[], [], [], []]
    for c in s.cables:
        if c.wires is not None:
            to, fr, w = c.wires
        else:
            to, fr, ix, _ = _product(c.axes)
            w = c.ids[ix]
        for a, b in zip(e, (s.verts[c.src[0]].like[3][fr], s.verts[c.dst[0]].like[3][to], w, np.full(len(to), c.next))):
            a.append(b)
    e = [np.concatenate(a) for a in e]
    return Flat(names, resp, push, top, e[0], e[1], e[2], e[3].astype(bool), *s.weights)


# ---------------------------------------------------------------- 6. a small library of shapes

def Switch():
    s = Shape("Switch")
    a, c = s.open("a", top=5), s.open("c")
    b = s.neurons("b", response="relu", top=5)
    s.cable(a, b, copy, next=True), s.cable(c, b, copy, next=True)
    return s


def MLP(*sizes, response="relu"):
    s = Shape("MLP " + "-".join(map(str, sizes)))
    last = s.open("x", sizes[0])
    for i, n in enumerate(sizes[1:], 1):
        end = i == len(sizes) - 1
        last = s.cable(last, s.neurons("y" if end else f"h{i}", n, response="straight" if end else response, push="each"))
    return s


def MaxPool(channels, n, k, stride, pad=0):
    """max(p, q) = p + relu(q - p), along one axis and then the other. Assumes signals are never negative."""
    s = Shape(f"MaxPool {k}")
    x = s.open("x", channels, n, n)
    for axis in "vh":
        m = slide(k, stride, pad).size(x.size[1] if axis == "v" else x.size[2])
        out = (channels, m, x.size[2]) if axis == "v" else (channels, x.size[1], m)
        look = lambda i: (copy, pick(stride, i - pad), copy) if axis == "v" else (copy, copy, pick(stride, i - pad))
        best = None
        for i in range(k):
            if best is None:
                best = s.neurons(f"{axis}{i}", *out)
                s.cable(x, best, *look(i), fixed=1)
                continue
            more = s.neurons(f"{axis}{i}more", *out, response="relu")
            s.cable(x, more, *look(i), fixed=1), s.cable(best, more, copy, copy, copy, fixed=-1)
            new = s.neurons("y" if axis == "h" and i == k - 1 else f"{axis}{i}", *out)
            s.cable(best, new, copy, copy, copy, fixed=1), s.cable(more, new, copy, copy, copy, fixed=1)
            best = new
        x = best
    return s


def ResBlock(c_in, c_out, n, stride=1):
    """Two convolutions plus a shortcut. Each normalization is a scale and a push per channel, as after training."""
    m = slide(3, stride, 1).size(n)
    s = Shape(f"ResBlock {c_in}-{c_out}" + (f" by {stride}" if stride > 1 else ""))
    x = s.open("x", c_in, n, n)
    c1 = s.cable(x, s.neurons("conv1", c_out, m, m), full, slide(3, stride, 1), slide(3, stride, 1))
    h = s.cable(c1, s.neurons("h", c_out, m, m, response="relu", push="first"), each, copy, copy)
    c2 = s.cable(h, s.neurons("conv2", c_out, m, m), full, slide(3, 1, 1), slide(3, 1, 1))
    y = s.neurons("y", c_out, m, m, response="relu", push="first")
    s.cable(c2, y, each, copy, copy)
    if c_in == c_out and stride == 1:
        s.cable(x, y, copy, copy, copy, fixed=1)
    else:
        a = s.cable(x, s.neurons("short", c_out, m, m), full, slide(1, stride), slide(1, stride))
        b = s.cable(a, s.neurons("short_norm", c_out, m, m, push="first"), each, copy, copy)
        s.cable(b, y, copy, copy, copy, fixed=1)
    return s


def ResNet(image, channels, blocks, classes, stem=(7, 2, 3), pool=(3, 2, 1)):
    """image: (channels, size). channels and blocks: one entry per stage. Every stage after the first halves the size."""
    s = Shape("ResNet")
    x = s.open("x", image[0], image[1], image[1])
    r, c = slide(*stem), channels[0]
    n = r.size(image[1])
    a = s.cable(x, s.neurons("stem", c, n, n), full, r, r)
    last = s.cable(a, s.neurons("stem_norm", c, n, n, response="relu", push="first"), each, copy, copy)
    if pool:
        last = s.add("pool", MaxPool(c, n, *pool), x=last).y
    for i, (c_out, reps) in enumerate(zip(channels, blocks), 1):
        for j in range(reps):
            block = ResBlock(last.size[0], c_out, last.size[1], 2 if i > 1 and j == 0 else 1)
            last = s.add(f"stage{i}_{j}", block, x=last).y
    c, n, _ = last.size
    mean = s.cable(last, s.neurons("mean", c, 1, 1), copy, every, every, fixed=1 / n ** 2)
    s.cable(mean, s.neurons("y", classes, push="each"))
    return s


def AlexNet(classes=1000):
    s = Shape("AlexNet")
    last = s.open("x", 3, 224, 224)
    for i, (c, k, stride, pad, pool) in enumerate([(64, 11, 4, 2, 1), (192, 5, 1, 2, 1), (384, 3, 1, 1, 0),
                                                   (256, 3, 1, 1, 0), (256, 3, 1, 1, 1)], 1):
        r = slide(k, stride, pad)
        n = r.size(last.size[1])
        last = s.cable(last, s.neurons(f"conv{i}", c, n, n, response="relu", push="first"), full, r, r)
        if pool:
            last = s.add(f"pool{i}", MaxPool(c, n, 3, 2), x=last).y
    for i, n in enumerate([4096, 4096, classes], 6):
        end = n == classes
        last = s.cable(last, s.neurons("y" if end else f"full{i}", n, response="straight" if end else "relu", push="each"))
    return s
