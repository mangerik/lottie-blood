// The JavaScript side of lottie.wasm.
//
//   const lottie = await LottieModule.load("lottie.wasm");
//   const player = new LottiePlayer(lottie, canvas, jsonText);
//   await player.loadImages();   // only needed when the animation has images
//   await player.loadSounds();   // only needed when it has sound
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

/** Samples per second of the mix. */
const RATE = 48000;
/** What starts sound that the browser held back until the user did something. */
const GESTURES = ["pointerdown", "pointerup", "keydown"];

export class LottiePlayer extends EventTarget {
  #m; #handle = 0n; #pixels = 0; #size = 0; #timer = 0; #last = null; #canvas; #ctx; #text;
  // Sound: the stretches to play, what they play, all of it mixed, and what plays the mix.
  #cues; #places = []; #sounds = new Map(); #mix = null; #audio = null; #gain; #source = null;
  #began = {}; #shown = 0; #wait = 0; #volume = 1; #muted = false;
  #wake = () => { if (this.playing) this.#audio.resume().catch(() => {}); };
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
    this.#cues = this.#readCues();
    this.info = this.#readInfo();
    this.#fit(width || this.info.width, height || this.info.height);
    this.draw();
  }

  #readInfo() {
    const size = 65536, at = this.#m.alloc(size);
    try {
      const n = this.#m.e.lottie_info(this.#handle, at, size) >>> 0;
      const info = JSON.parse(new TextDecoder().decode(this.#m.view(at, n).slice()));
      this.#places = info.sounds;
      return { ...info, sounds: info.sounds.filter((_, i) => !this.#sounds.has(i)) };
    } finally { this.#m.free(at, size); }
  }

  #readCues() {
    const size = this.#m.e.lottie_cues(this.#handle, 0, 0) >>> 0;
    if (!size) return new Float64Array();
    const at = this.#m.alloc(size);
    try {
      this.#m.e.lottie_cues(this.#handle, at, size);
      return new Float64Array(this.#m.view(at, size).slice().buffer);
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
  loadImages(base) { return this.#load(this.info.images, base, (id, blob) => this.setImage(id, blob)); }

  /** The same for sounds. */
  loadSounds(base) { return this.#load(this.info.sounds, base, (id, blob) => this.setSound(id, blob)); }

  async #load(list, base, give) {
    const inside = list.some(i => !i.path) ? JSON.parse(this.#text).assets : [];
    const failed = [];
    await Promise.all(list.map(async ({ id, path }) => {
      if (path && !base) return;
      try {
        const reply = await fetch(path ? new URL(path, base) : inside.find(a => a.id === id && a.p).p);
        if (reply.ok && await give(id, await reply.blob())) return;
      } catch {}
      failed.push(id);
    }));
    return failed;
  }

  /** Whether the animation plays any sound. `info.sounds` lists the ones still to load. */
  get hasSound() { return this.#cues.length > 0; }

  /** From 0 to 1. */
  get volume() { return this.#volume; }
  set volume(v) { this.#volume = Math.min(Math.max(+v || 0, 0), 1); this.#level(); }
  get muted() { return this.#muted; }
  set muted(v) { this.#muted = !!v; this.#level(); }
  #level() { this.#gain?.gain.setTargetAtTime(this.#muted ? 0 : this.#volume, this.#audio.currentTime, .01); }

  /** Decodes `blob`, in any format the browser plays, as sound `id`. Resolves to whether it worked. */
  async setSound(id, blob) {
    try {
      const at = this.#places.findIndex(s => s.id === id);
      if (at < 0) return false;
      let sound = await new OfflineAudioContext(2, 1, RATE).decodeAudioData(await blob.arrayBuffer());
      if (sound.numberOfChannels > 2) {
        const page = new OfflineAudioContext(2, sound.length, RATE), all = page.createBufferSource();
        all.buffer = sound; all.connect(page.destination); all.start();
        sound = await page.startRendering();
      }
      if (!this.#handle) return false;
      this.#sounds.set(at, sound); this.#mix = null;
      this.info = this.#readInfo();
      if (this.playing) this.#listen();
      return true;
    } catch { return false; }
  }

  /** Everything heard, as one buffer as long as the animation. `mixer.blood` has the same. */
  mix() {
    if (this.#mix || !this.#sounds.size) return this.#mix;
    const length = Math.min(this.info.frames / this.info.fps, 600), cues = this.#cues;
    const mix = new AudioBuffer({ numberOfChannels: 2, length: Math.max(Math.round(length * RATE), 1), sampleRate: RATE });
    const first = t => Math.ceil(Math.max(t * RATE - 1e-5, 0));
    for (let i = 0; i < cues.length; i += 9) {
      const [at, t0, t1, s0, s1, ...gains] = cues.subarray(i, i + 9), sound = this.#sounds.get(at);
      if (!sound) continue;
      const time = t1 - t0, speed = (s1 - s0) / time, end = Math.min(first(t1), mix.length);
      // Without a change of speed, samples are copied as they are.
      const plain = Math.abs(s1 - s0 - time) * RATE < .5, shift = Math.floor((s0 - t0) * RATE + .5001);
      // A sound that goes faster is averaged over the samples it skips.
      const taps = Math.min(Math.max(Math.ceil(Math.abs(speed) - .01), 1), 16);
      for (let c = 0; c < 2; c++) {
        const from = sound.getChannelData(Math.min(c, sound.numberOfChannels - 1)), to = mix.getChannelData(c);
        const g0 = gains[c * 2], g1 = gains[c * 2 + 1], last = from.length;
        for (let n = first(t0); n < end; n++) {
          const along = n / RATE - t0;
          let v = 0;
          if (plain) { const k = n + shift; v = k >= 0 && k < last ? from[k] : 0; } else {
            for (let j = 0; j < taps; j++) {
              const x = (s0 + speed * along) * RATE + ((j + .5) / taps - .5) * speed, k = Math.floor(x), f = x - k;
              if (k < -2 || k > last) continue;
              const p = from[k - 1] || 0, q = from[k] || 0, r = from[k + 1] || 0, s = from[k + 2] || 0;
              v += (q + .5 * f * (r - p + f * (2 * p - 5 * q + 4 * r - s + f * (3 * (q - r) + s - p)))) / taps;
            }
          }
          to[n] += v * (g0 + (g1 - g0) * along / time);
        }
      }
    }
    return this.#mix = mix;
  }

  /** Gets the sound going, once the browser allows it. */
  #listen() {
    if (!this.mix()) return;
    if (!this.#audio) {
      this.#audio = new AudioContext();
      this.#gain = this.#audio.createGain();
      this.#gain.gain.value = this.#muted ? 0 : this.#volume;
      this.#gain.connect(this.#audio.destination);
      // It can also stop by itself, such as for a phone call.
      this.#audio.onstatechange = () => this.#start();
      for (const g of GESTURES) addEventListener(g, this.#wake, true);
    }
    this.#wake();
    this.#start();
  }

  /** Plays the mix from the current frame. */
  #start() {
    this.#stop();
    const { frame, speed, loop } = this, mix = this.#mix, at = frame / this.info.fps;
    this.#began = { speed, loop }; this.#shown = frame;
    if (!this.playing || !mix || this.#audio.state !== "running" || !(speed > 0 && speed <= 16) || at >= mix.duration) return;
    const source = this.#source = this.#audio.createBufferSource();
    source.buffer = mix; source.playbackRate.value = speed;
    // An animation that goes on after the mix ends starts it again by itself.
    this.#began.round = source.loop = loop && Math.abs(this.info.frames / this.info.fps - mix.duration) < .001;
    source.connect(this.#gain); source.start(0, at);
    this.#began.at = at; this.#began.time = this.#audio.currentTime; this.#began.patience = performance.now() + 500;
  }

  #stop() {
    if (!this.#source) return;
    this.#source.stop(); this.#source.disconnect(); this.#source = null;
  }

  /** `next`, moved to the frame whose sound is heard at `now`: little by little, or at once when far off. */
  #follow(next, now) {
    if (this.frame !== this.#shown || this.speed !== this.#began.speed || this.loop !== this.#began.loop) { this.#start(); return next; }
    if (!this.#source) return next;
    const { contextTime = 0, performanceTime = 0 } = this.#audio.getOutputTimestamp?.() ?? {}, age = now - performanceTime;
    const { at, time, speed, round, patience } = this.#began, passed = contextTime + age / 1000 - time;
    // The picture waits for sound that is on its way, but not for a device that stands still.
    if (!contextTime || age > 250 || passed < 0) return now < patience ? this.frame : next;
    this.#began.patience = 0;
    const { fps, frames } = this.info;
    let off = (at + passed * speed) * fps - next;
    if (round) off -= Math.round(off / frames) * frames;
    else if (at + passed * speed > this.#mix.duration) return next;
    next += Math.abs(off) > fps / 10 ? off : off / 10;
    return next < 0 ? this.loop ? next + frames : 0 : next;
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
    this.#listen();
    // The picture gives sound a moment to get going, so its first notes are not lost.
    this.#wait = this.#audio && this.#audio.state !== "running" ? performance.now() + 300 : 0;
    const step = now => {
      if (now < this.#wait && this.#audio.state !== "running") this.#last = now;
      let next = this.frame + (now - (this.#last ?? now)) / 1000 * this.info.fps * this.speed;
      this.#last = now;
      if (this.#audio) next = this.#follow(next, now);
      if (next >= this.info.frames && !this.loop) { this.pause(); this.seek(this.info.frames - 1); return; }
      this.#shown = this.frame = next % this.info.frames;
      if (next >= this.info.frames && this.#audio && !this.#began.round) this.#start();
      this.#timer = requestAnimationFrame(step);
      this.draw();
    };
    this.#timer = requestAnimationFrame(step);
    this.dispatchEvent(new Event("state"));
  }

  pause() {
    if (!this.playing) return;
    this.playing = false; cancelAnimationFrame(this.#timer);
    this.#stop(); this.#audio?.suspend().catch(() => {});
    this.dispatchEvent(new Event("state"));
  }

  /** Frees the animation. The player cannot be used afterwards. */
  close() {
    this.pause();
    if (this.#pixels) this.#m.free(this.#pixels, this.#size);
    if (this.#handle) this.#m.e.lottie_close(this.#handle);
    this.#pixels = 0; this.#handle = 0n;
    for (const g of GESTURES) removeEventListener(g, this.#wake, true);
    if (this.#audio) { this.#audio.onstatechange = null; this.#audio.close().catch(() => {}); }
    this.#audio = this.#gain = this.#mix = null; this.#sounds.clear();
  }
}
