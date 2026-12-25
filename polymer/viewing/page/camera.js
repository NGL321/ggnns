// Which part of the page is on screen, and how large.

class Camera {
  /** `smallest` and `largest` limit how far you can zoom. */
  constructor({ smallest = 0.02, largest = 8 } = {}) {
    Object.assign(this, { scale: 1, x: 0, y: 0, smallest, largest });
  }

  /** From the screen to the page. */
  toPage(screenX, screenY) {
    return [(screenX - this.x) / this.scale, (screenY - this.y) / this.scale];
  }

  pan(dx, dy) {
    this.x += dx;
    this.y += dy;
  }

  /** Zoom while keeping one point of the screen where it is. */
  zoomAt(screenX, screenY, factor) {
    const scale = Math.min(this.largest, Math.max(this.smallest, this.scale * factor));
    const [x, y] = this.toPage(screenX, screenY);
    Object.assign(this, { scale, x: screenX - x * scale, y: screenY - y * scale });
  }

  /** The view that shows a rectangle, but no smaller than `smallest`.
   *  If it doesn't fit at that size, the start of the flow is what shows. */
  viewOf(rect, screen, { smallest = 0, largest = 1.4, flowsDown = false } = {}) {
    const margin = Math.min(40, screen.width * 0.05);
    const fits = Math.min((screen.width - 2 * margin) / rect.width, (screen.height - 2 * margin) / rect.height);
    const scale = Math.min(largest, Math.max(smallest, fits));
    const [width, height] = [rect.width * scale, rect.height * scale];
    const startX = !flowsDown && width > screen.width - margin ? margin : (screen.width - width) / 2;
    const startY = flowsDown && height > screen.height - margin ? margin : (screen.height - height) / 2;
    return { scale, x: startX - rect.x * scale, y: startY - rect.y * scale };
  }

  set({ scale, x, y }) {
    Object.assign(this, { scale, x, y });
  }

  /** Move to a view over a short time. `redraw` is called for every frame. */
  glideTo(view, redraw) {
    cancelAnimationFrame(this.frame);
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      this.set(view);
      redraw();
      return;
    }
    const from = { scale: this.scale, x: this.x, y: this.y };
    const began = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - began) / 260);
      const eased = 1 - (1 - t) ** 3;
      const mix = (key) => from[key] + (view[key] - from[key]) * eased;
      this.set({ scale: mix("scale"), x: mix("x"), y: mix("y") });
      redraw();
      if (t < 1) this.frame = requestAnimationFrame(step);
    };
    this.frame = requestAnimationFrame(step);
  }
}
