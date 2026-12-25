# Networks as message passing

The book behind this library: an interactive page in seven chapters, from neurons and wires to monomers, polymers and known networks.

- Read it by opening `index.html` in a browser.
- Change it in `source/`: one file per chapter in `chapters/`, one per drawing in `scripts/`, and the styles in `style.css`. The numbers in the file names set the order.
- Then run `python book/build.py`. It writes `index.html` and `net.js`, the two files that are uploaded. The tests fail if they don't match the source.
