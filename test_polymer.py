import time, numpy as np
from polymer import *
relu = lambda z: np.maximum(z, 0)

def vals(f, name, x): return x[f.where(name)]
def learned(f, src, dst, shape):           # weights of one cable, read back off the wires
    s, d = f.where(src), f.where(dst); A = f.matrix() + f.matrix(True); return A[np.ix_(d, s)]
def trip(f, label):
    t = time.time(); p = parse(f); ok = unroll(p) == f
    none = sum(len(c.wires[0]) for c in p.cables if c.wires is not None)
    print(f"{label}: {len(f.names)} neurons, {len(f.src)} wires -> {len(p.verts)} vertices, {len(p.cables)} cables; round trip {ok}; wires without a rule {none}; {time.time()-t:.1f}s")
    assert ok; return p

# 1 gated memories
cell = Shape("Cell"); a = cell.open("a", top=5); c = cell.open("c")
b = cell.add("gate", Switch(), a=a, c=c).b
k = cell.neurons("k"); cell.cable(b, k, copy, next=True); cell.cable(k, k, copy, next=True)
net = Shape("Three cells"); net.add("cell", cell, copies=3); f = unroll(net)
f.weights[:] = [1, -5, 1, .9]
r = run(f, {f"cell{i}.a": 3 for i in range(3)} | {f"cell{i}.c": 0 for i in range(3)}, 4)
print(r[:, f.where("cell2.k")].ravel()); assert np.allclose(r[-1, f.where("cell2.k")], 8.13)
p = trip(f, "cells"); print(p); f.weights[1] = -.1; q = parse(f); print(q)
assert [x for x in str(q).split("\n") if "->" in x] == [x for x in str(p).split("\n") if "->" in x]
f.save("/tmp/f.json"); assert Flat.load("/tmp/f.json") == f

# 2 conv
s = Shape("conv"); x = s.open("x", 7); s.cable(x, s.neurons("y", 5), slide(3)); f = unroll(s); v = np.arange(7.)**2
assert np.allclose(vals(f, "y", run(f, {"x": v})[0]), np.convolve(v, f.weights[::-1], "valid")); print(trip(f, "conv"))

# 3 residual
s = Shape("res"); x = s.open("x", 2); h = s.cable(x, s.neurons("h", 3)); y = s.neurons("y", 2); s.cable(h, y); s.cable(x, y, copy, fixed=1)
f = unroll(s); v = np.array([1., -2]); W1, W2 = learned(f, "x", "h", 0), learned(f, "h", "y", 0)
assert np.allclose(vals(f, "y", run(f, {"x": v})[0]), W2 @ W1 @ v + v); print(trip(f, "residual"))
A = f.matrix(); z = np.zeros(7); z[:2] = v
for _ in range(3): z = np.r_[v, (A @ z)[2:]]
assert np.allclose(z, run(f, {"x": v})[0])

# 4 turner
s = Shape("turner"); x = s.neurons("x", push=2.0); y = s.neurons("y"); s.cable(x, y, copy, next=True, fixed=1); s.cable(y, x, copy, next=True, fixed=-1)
f = unroll(s); r = run(f, {}, 8, start=[2, 1]); print(r.tolist()); assert (r[3] == [2, 1]).all() and (r[7] == [2, 1]).all(); print(trip(f, "turner"))

# 5 hypernetwork
def hyper(pred=True):
    net = Shape("Hyper"); z = net.open("z", 3); x = net.open("x", 4); target = MLP(4, 5, 3)
    first = net.add("first", MLP(3, 8, 6), x=z)
    hy = net.add("hyper", MLP(6, 10, count(target)["learned"])); net.cable(first.y, hy.x)
    main = net.add("main", target, x=x, weights_from=hy.y); net.low_rank(main.y, net.neurons("out", 6), 2); return net
net = hyper(); print(net, count(net)); f = unroll(net); rng = np.random.default_rng(3); worst = 0
for _ in range(50):
    z, x = rng.normal(size=3), rng.normal(size=4); o = run(f, {"z": z, "x": x})[0]; g = lambda n: vals(f, n, o)
    w = g("hyper.y"); b1, W1, b2, W2 = None, None, None, None
    # order of allocation: pushes h1, y first, then cables
    b1, b2, W1, W2 = w[:5], w[5:8], w[8:28].reshape(5, 4), w[28:].reshape(3, 5)
    y = W2 @ relu(W1 @ x + b1) + b2; worst = max(worst, abs(g("main.y") - y).max())
    R = learned(f, "y_to_out", "out", 0) @ learned(f, "main.y", "y_to_out", 0); worst = max(worst, abs(g("out") - R @ y).max())
print("hyper worst", worst, "rank", np.linalg.matrix_rank(R)); assert worst < 1e-12
assert (~f.fixed).sum() == count(net)["learned"]; p = trip(f, "hyper"); print(p)

# 6 small resnet against plain numpy
def conv(x, K, stride, pad):
    C, n, _ = x.shape; k = K.shape[-1]; X = np.pad(x, ((0, 0), (pad, pad), (pad, pad))); m = (n + 2*pad - k)//stride + 1
    return np.array([[[ (X[:, i*stride:i*stride+k, j*stride:j*stride+k]*K[o]).sum() for j in range(m)] for i in range(m)] for o in range(len(K))])
net = ResNet((3, 8), (2, 4), (1, 1), 5, stem=(3, 1, 1), pool=(2, 2, 0)); print(net, count(net)); f = unroll(net)
take = iter(range(0)); W = {}
def cab(src, dst):
    m = np.isin(f.src, f.where(src)) & np.isin(f.dst, f.where(dst)); ids = np.unique(f.wid[m]); return f.weights[ids]
x = rng.random((3, 8, 8)); o = run(f, {"x": x})[0]
push = lambda n, c: f.weights[f.push[f.where(n)]].reshape(c, -1)[:, 0][:, None, None]
h = relu(cab("stem", "stem_norm")[:, None, None]*conv(x, cab("x", "stem").reshape(2, 3, 3, 3), 1, 1) + push("stem_norm", 2))
h = h.reshape(2, 4, 2, 4, 2).max((2, 4)); assert np.allclose(vals(f, "pool.y", o), h.ravel())
prev = "pool.y"
for blk, ci, co, st in (("stage1_0", 2, 2, 1), ("stage2_0", 2, 4, 2)):
    c = conv(h, cab(prev, blk+".conv1").reshape(co, ci, 3, 3), st, 1); g = relu(cab(blk+".conv1", blk+".h")[:, None, None]*c + push(blk+".h", co))
    c = conv(g, cab(blk+".h", blk+".conv2").reshape(co, co, 3, 3), 1, 1); y = cab(blk+".conv2", blk+".y")[:, None, None]*c + push(blk+".y", co)
    sh = h if st == 1 else cab(blk+".short", blk+".short_norm")[:, None, None]*conv(h, cab(prev, blk+".short").reshape(co, ci, 1, 1), 2, 0) + push(blk+".short_norm", co)
    h = relu(y + sh); prev = blk+".y"; assert np.allclose(vals(f, prev, o), h.ravel()), blk
y = learned(f, "mean", "y", 0) @ h.mean((1, 2)) + f.weights[f.push[f.where("y")]]
print("resnet gap", abs(vals(f, "y", o) - y).max()); assert np.allclose(vals(f, "y", o), y)
p = trip(f, "small resnet"); print(p)
# overlapping max pool as in AlexNet
mp = MaxPool(2, 7, 3, 2); f = unroll(mp); x = rng.random((2, 7, 7)); o = run(f, {"x": x})[0]
assert np.allclose(vals(f, "y", o).reshape(2, 3, 3), [[[x[c, 2*i:2*i+3, 2*j:2*j+3].max() for j in range(3)] for i in range(3)] for c in range(2)])
trip(f, "max pool 3 by 2")
mp1 = MaxPool(2, 8, 3, 2, 1); f = unroll(mp1); x = rng.random((2, 8, 8)); X = np.pad(x, ((0,0),(1,1),(1,1))); o = run(f, {"x": x})[0]
assert np.allclose(vals(f, "y", o).reshape(2, 4, 4), [[[X[c, 2*i:2*i+3, 2*j:2*j+3].max() for j in range(4)] for i in range(4)] for c in range(2)]); trip(f, "max pool padded")
assert count(AlexNet())["learned"] == 61100840 and count(ResNet((3, 224), (64, 128, 256, 512), (2, 2, 2, 2), 1000))["learned"] == 11689512
# count agrees with unroll; matrix run agrees with wire run
for s in (MLP(4, 5, 3), net, mp):
    f = unroll(s); c = count(s); assert (c["neurons"], c["wires"], c["learned"]) == (len(f.names), len(f.src), int((~f.fixed).sum())), (c, len(f.names), len(f.src), (~f.fixed).sum())
own = Shape("own"); own.add("m", MLP(2, 3, 1), copies=4, own=True); f = unroll(own); print(count(own), len(f.names), len(f.src), (~f.fixed).sum()); trip(f, "own copies")
sh = Shape("sh"); sh.add("m", MLP(2, 3, 1), copies=4); f = unroll(sh); print(count(sh), (~f.fixed).sum()); print(trip(f, "shared copies"))
print("ALL PASS")
