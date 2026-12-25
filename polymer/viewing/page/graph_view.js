// The network as a graph: layers and blocks, joined by cables or single wires.

class GraphView {
  constructor(painter) {
    this.painter = painter;
    this.camera = new Camera();
  }

  /** The routes of the cables, and the wires inside them. */
  arrange(scene) {
    this.scene = scene;
    const { network, edges, layout } = scene;
    const { flowsDown } = layout;
    for (const edge of edges) {
      edge.route = routeEdge(edge, layout);
      edge.flat = flattenRoute(edge.route, flowsDown);
      edge.middle = routeMiddle(edge.route, edge);
      edge.angle = arrivalAngle(edge, flowsDown);
      edge.path = new Path2D();
      traceRoute(edge.path, edge.sign < 0 ? edge.route : stopShort(edge.route, 4 + cableWidth(edge.wires), edge.angle), flowsDown);
      if (edge.from.kind === "layer" && edge.from.open && edge.to.kind === "layer" && edge.to.open) {
        edge.drawn = this.drawnWires(network, edge, layout);
      }
    }
  }

  drawnWires(network, edge, layout) {
    const { links, standOut, complete, count } = wiresOf(network, edge);
    return {
      complete,
      count,
      links: links.map((wires) => ({
        paths: traceWires(wires, edge, layout),
        few: wires.length <= MOST_ARROWS,
        opacity: Math.max(0.06, Math.min(0.85, 180 / (wires.length + 200))),
      })),
      standOut: traceWires(standOut, edge, layout),
    };
  }

  get area() {
    return { left: 0, top: 0, ...this.painter.screen };
  }

  /** The view to start from: everything, or as much as stays readable. */
  home() {
    const { network, layout } = this.scene;
    const unrolled = network.layers.every((layer) => layer.open);
    const smallest = unrolled ? 0 : this.painter.screen.width < 700 ? 0.62 : 0.36;
    return this.camera.viewOf(layout.bounds, this.painter.screen, { smallest, flowsDown: layout.flowsDown });
  }

  all() {
    return this.scene.layout.bounds;
  }

  viewOf(rect) {
    const { flowsDown } = this.scene.layout;
    return this.camera.viewOf(rect, this.painter.screen, { largest: Math.max(this.camera.scale, 1.4), flowsDown });
  }

  rectOf(node) {
    const { layout } = this.scene;
    return pageRect(layout.boxes.get(node), layout);
  }

  draw(scene) {
    this.painter.draw(scene, this.camera);
  }

  /** What is at a point of the screen: a selection, plus {fold: true} on the frame of an open node. */
  whatIsAt(screenX, screenY) {
    const { camera } = this;
    const [x, y] = camera.toPage(screenX, screenY);
    const { layout, edges } = this.scene;
    const inside = (rect, pad = 0) =>
      x >= rect.x - pad && x <= rect.x + rect.width + pad && y >= rect.y - pad && y <= rect.y + rect.height + pad;

    const hits = [...layout.boxes.values()].filter((box) => box.node.parent && inside(pageRect(box, layout), 4));
    const closed = hits.find((box) => !box.ranks);
    if (closed) {
      const { node, art } = closed;
      if (!node.open) return { node };
      const [left, top] = artCorner(closed, layout);
      const place = art.placeAt(x - left, y - top);
      return place === null ? { node, fold: true } : { node, position: node.first + place };
    }

    const reach = 9 / camera.scale;
    const nearest = edges
      .map((edge) => ({ edge, distance: distanceToRoute(edge.flat, x, y) }))
      .sort((one, other) => one.distance - other.distance)[0];
    if (nearest && nearest.distance < reach + cableWidth(nearest.edge.wires) / 2) return { edge: nearest.edge };

    const frame = hits.at(-1);
    if (!frame) return null;
    const rect = pageRect(frame, layout);
    return { node: frame.node, fold: y < rect.y + SPACE.header };
  }
}
