// The JavaScript side of lottie.wasm.
//
//   const lottie = await LottieModule.load("lottie.wasm");
//   const player = new LottiePlayer(lottie, canvas, jsonText);
//   player.play();

export class LottieModule {
  /** `source` is a URL, or the module's bytes. */
  static async load(source) {
    const bytes = typeof source === "string" ? await (await fetch(source)).arrayBuffer() : source;
    const { instance } = await WebAssembly.instantiate(bytes, {});
    instance.exports.__wasm_call_ctors?.();
    return new LottieModule(instance.exports);
  }

  constructor(exports) { this.e = exports; }

  alloc(size) {
    const at = this.e.blood_alloc(size, 16) >>> 0;
    if (!at) throw new Error("Out of memory");
    return at;
  }

  free(at, size) { this.e.blood_free(at, size); }

  /** A fresh view: memory moves when it grows, so never keep one across calls. */
  view(at, size) { return new Uint8ClampedArray(this.e.memory.buffer, at, size); }
}

export class LottiePlayer extends EventTarget {
  #m; #handle = 0n; #pixels = 0; #size = 0; #timer = 0; #last = 0; #canvas; #ctx;
  frame = 0; speed = 1; loop = true; playing = false;

  constructor(module, canvas, json, { width = 0, height = 0 } = {}) {
    super();
    this.#m = module; this.#canvas = canvas; this.#ctx = canvas.getContext("2d");
    const text = new TextEncoder().encode(typeof json === "string" ? json : JSON.stringify(json));
    const at = module.alloc(text.length || 1);
    try {
      module.view(at, text.length).set(text);
      this.#handle = module.e.lottie_open(at, text.length, width, height);
    } finally { module.free(at, text.length || 1); }
    if (!this.#handle) throw new Error("Not a Lottie animation");
    this.info = this.#readInfo();
    this.#fit(width || this.info.width, height || this.info.height);
    this.draw();
  }

  #readInfo() {
    const size = 65536, at = this.#m.alloc(size);
    try {
      const n = this.#m.e.lottie_info(this.#handle, at, size) >>> 0;
      return JSON.parse(new TextDecoder().decode(this.#m.view(at, n).slice()));
    } finally { this.#m.free(at, size); }
  }

  #fit(width, height) {
    if (this.#pixels) this.#m.free(this.#pixels, this.#size);
    this.#pixels = 0;
    this.#size = width * height * 4;
    this.#pixels = this.#m.alloc(this.#size);
    this.#canvas.width = width; this.#canvas.height = height;
  }

  /** Draws at a new size in pixels. Shapes are redrawn, so they stay sharp. */
  resize(width, height) {
    if (width === this.#canvas.width && height === this.#canvas.height) return;
    if (!this.#m.e.lottie_resize(this.#handle, width, height)) throw new Error("Bad size");
    this.#fit(width, height);
    this.draw();
  }

  draw() {
    const { width, height } = this.#canvas;
    if (!this.#m.e.lottie_draw(this.#handle, this.frame, this.#pixels, this.#size)) throw new Error("Could not draw");
    this.#ctx.putImageData(new ImageData(this.#m.view(this.#pixels, this.#size), width, height), 0, 0);
    this.dispatchEvent(new Event("frame"));
  }

  seek(frame) { this.frame = Math.min(Math.max(frame, 0), Math.max(this.info.frames - 1, 0)); this.draw(); }

  play() {
    if (this.playing || !this.info.frames) return;
    if (!this.loop && this.frame >= this.info.frames - 1) this.frame = 0;
    this.playing = true; this.#last = performance.now();
    const step = now => {
      const next = this.frame + (now - this.#last) / 1000 * this.info.fps * this.speed;
      this.#last = now;
      if (next >= this.info.frames && !this.loop) { this.pause(); this.seek(this.info.frames - 1); return; }
      this.frame = next % this.info.frames;
      this.#timer = requestAnimationFrame(step);
      this.draw();
    };
    this.#timer = requestAnimationFrame(step);
    this.dispatchEvent(new Event("state"));
  }

  pause() {
    if (!this.playing) return;
    this.playing = false; cancelAnimationFrame(this.#timer);
    this.dispatchEvent(new Event("state"));
  }

  /** Frees the animation. The player cannot be used afterwards. */
  close() {
    this.pause();
    if (this.#pixels) this.#m.free(this.#pixels, this.#size);
    if (this.#handle) this.#m.e.lottie_close(this.#handle);
    this.#pixels = 0; this.#handle = 0n;
  }
}
