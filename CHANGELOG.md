# Changelog

What a user would notice, newest first. The reasons are in the commit messages.

## Unreleased

### Added

- `find_recursions` finds the rule behind a shape that contains itself, and `with_levels` uses the rule at another depth. See [Recursion](docs/recursion.md).
- `parse` finds blocks that are made of smaller versions of themselves, and calls them `A level 0`, `A level 1`, and so on.
- The viewer says how many levels deep a network contains itself.
- Example: a fractal network.
- An experiment with every polymer of two and three monomers, sorted into families, with an atlas page. See [Simple polymers](research/simple_polymers/README.md).
- An experiment with the eigenvectors of all these polymers, for three ways to count degrees, with a page that draws each one. See [Eigenvectors](research/eigenvectors/README.md).
- A page with what is known about polymers so far, across experiments. See [What we know so far](research/README.md).
- The book, with its earlier versions in the history.
- A page that links every exploration, with its write-up, page and state: of simple polymers, and of large networks that hide them. See [Research on simple polymers](docs/polymer-research.md).
- A learning path through the book and the explorations, with questions to answer before reading on. See [A learning path](docs/learning.md).

### Changed

- The levels of nested modules are called `A level 0`, `A level 1`, ... after parsing. They used to be `A`, `B`, `C`.

### Fixed

- `parse` went on forever if a block was called, for example, `inner.inner` next to another block called `inner`.
- In the research on polymers, 1,558 short names stood for two polymers each. Every polymer has a name of its own now.

## 0.1.0

The first version in separate files. It was only tracked as a whole, so this is a summary.

### Added

- Shapes, cables and their rules, unrolling, running, counting without unrolling
- `parse` with rows, copies, repeated blocks and monomers
- The viewer, as a graph and as an adjacency matrix
- Examples, documentation and tests

### Fixed, compared with the single-file draft

- The first input of a stepwise list was delivered twice through `next` cables.
- Different fixed weights kept neurons apart that are wired alike.
- Blocks with different listed wires counted as equal.
- A block and a row could end up at the same address after parsing.
