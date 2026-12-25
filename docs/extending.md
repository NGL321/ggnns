# Extending

## Where things live

One folder per activity, and one file per class or public function:

```
polymer/
  storing/     Flat
  rules/       full, every, each, copy, slide, ring, pick, and how axes combine
  building/    Shape and what it is made of
  unrolling/   shape -> blueprint -> Flat, and counting
  running/     responses, the order of computation, run
  parsing/     Flat -> rows and cables -> blocks -> shape, and the monomers
  recursion/   shapes with holes, and the rule behind shapes that contain themselves
  shapes/      ready-made networks
  viewing/     the graph viewer; its page is plain JavaScript in viewing/page/
docs/          these pages
examples/      one short script per network
tests/         one file per folder above, plus the docs and the examples
```

Between a shape and a flat graph sits the *blueprint*: every layer, cable and weight has its place, but no wires are written out. `unroll`, `count` and `view` all start from it.

Parsing works on a small tree: a `Row` is a group of neurons, a `Block` holds rows and other blocks, and a `RowCable` joins two rows. Folding only moves rows into blocks. It never touches the cables, and that is why nothing can get lost. The search for recursion goes one step further back: a `Level` is only a plan for a block, and levels may overlap, until the best ones are chosen and folded.

## Add a rule

1. Write `rules/my_rule.py` with a frozen dataclass that extends `Rule`. It needs `wires` and `number_count`. Add `check` if some sizes can't work, and `wire_count` if there is a quicker way than making the wires.
2. Import it in `rules/__init__.py` and `polymer/__init__.py`.
3. Teach the viewer the same rule in `viewing/page/rules.js`. A test compares the two, rule by rule.
4. To have `parse` recognize it, add it to `parsing/candidates.py`.

## Add a response

Add a function to `running/responses.py` and list it in `RESPONSES`.

## Add a shape

Write a function in `shapes/` that returns a `Shape`, and compare it with plain NumPy in `tests/test_shapes.py`.

## Tests and docs

```
pip install -e ".[test]"
pytest
```

The tests also run every Python sample in the docs, compare its output with the text block below it, and check that the [reference](reference.md) names everything public. If a change makes the docs wrong, the tests fail.

## Commits

One commit per change, with the reason in the message. A bug fix comes with a test that fails without it. Everything a user would notice also gets a line in [CHANGELOG.md](../CHANGELOG.md).
