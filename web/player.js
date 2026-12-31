// The JavaScript side of lottie.wasm.
//
//   const lottie = await LottieModule.load("lottie.wasm");
//   const player = new LottiePlayer(lottie, canvas, jsonText);
//   await player.loadImages();   // only needed when the animation has images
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
  #m; #handle = 0n; #pixels = 0; #size = 0; #timer = 0; #last = null; #canvas; #ctx; #text;
  frame = 0; speed = 1; loop = true; playing = false;

  constructor(module, canvas, json, { width = 0, height = 0 } = {}) {
    super();
    this.#m = module; this.#canvas = canvas; this.#ctx = canvas.getContext("2d");
    this.#text = typeof json === "string" ? json : JSON.stringify(json);
    const text = new TextEncoder().encode(this.#text);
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

  /** Gives image `id` its picture as straight RGBA, without drawing. Returns whether it fits. */
  setPixels(id, width, height, rgba) {
    return this.#give(id, rgba, (at, n, data, size) => this.#m.e.lottie_image(this.#handle, at, n, width, height, data, size));
  }

  /** Supplies the TrueType or OpenType file for one of `info.fonts`, and draws. Returns whether it could be read. */
  setFont(name, bytes) {
    const ok = this.#give(name, new Uint8Array(bytes), (at, n, data, size) => this.#m.e.lottie_font(this.#handle, at, n, data, size));
    if (ok) this.draw();
    return ok;
  }

  /**
   * Replaces the text of the layers called `name`, or the color of shapes, as "#rrggbb". `info.fields`
   * lists the names. Returns whether there was such a layer.
   */
  set(name, value) {
    const ok = this.#give(name, new TextEncoder().encode(value), (at, n, data, size) => this.#m.e.lottie_set(this.#handle, at, n, data, size));
    if (ok) this.draw();
    return ok;
  }

  #give(name, data, call) {
    const key = new TextEncoder().encode(name), size = key.length + data.length, at = this.#m.alloc(size);
    let ok;
    try {
      this.#m.view(at, key.length).set(key);
      this.#m.view(at + key.length, data.length).set(data);
      ok = !!call(at, key.length, at + key.length, data.length);
    } finally { this.#m.free(at, size); }
    if (ok) this.info = this.#readInfo();
    return ok;
  }

  /** Decodes `blob`, in any format the browser reads, as image `id`. Resolves to whether it worked. */
  async setImage(id, blob) {
    try {
      const picture = await createImageBitmap(blob, { colorSpaceConversion: "none" });
      const { width, height } = picture, page = new OffscreenCanvas(width, height).getContext("2d");
      page.drawImage(picture, 0, 0); picture.close();
      if (!this.#handle || !this.setPixels(id, width, height, page.getImageData(0, 0, width, height).data)) return false;
      this.draw();
      return true;
    } catch { return false; }
  }

  /**
   * Loads the images still missing: ones inside the file and, given a `base` URL, ones beside it.
   * Resolves to the ids that failed.
   */
  async loadImages(base) {
    const inside = this.info.images.some(i => !i.path) ? JSON.parse(this.#text).assets : [];
    const failed = [];
    await Promise.all(this.info.images.map(async ({ id, path }) => {
      if (path && !base) return;
      try {
        const reply = await fetch(path ? new URL(path, base) : inside.find(a => a.id === id && a.p).p);
        if (reply.ok && await this.setImage(id, await reply.blob())) return;
      } catch {}
      failed.push(id);
    }));
    return failed;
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
    this.playing = true;
    // The clock starts at the first step: its time can be earlier than the call to play().
    this.#last = null;
    const step = now => {
      const next = this.frame + (now - (this.#last ?? now)) / 1000 * this.info.fps * this.speed;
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
