/* MindMap viewer — embedded payload decoding: base64 -> gzip -> JSON/bin. */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});

  const B64CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
  const B64MAP = (() => {
    const m = new Int16Array(128).fill(-1);
    for (let i = 0; i < 64; i++) m[B64CHARS.charCodeAt(i)] = i;
    return m;
  })();

  /* Memory-friendly base64 decode: works on the (possibly huge) string in
   * 4-char groups without the intermediate binary-string atob produces. */
  function b64ToBytes(str) {
    let len = str.length;
    while (len && (str.charCodeAt(len - 1) === 61)) len--;   // trim '='
    const out = new Uint8Array(Math.floor(len * 3 / 4));
    let o = 0, acc = 0, bits = 0;
    for (let i = 0; i < len; i++) {
      const c = str.charCodeAt(i);
      if (c === 10 || c === 13 || c === 32) continue;        // tolerate newlines
      const v = B64MAP[c] !== undefined ? B64MAP[c] : -1;
      acc = (acc << 6) | v;
      bits += 6;
      if (bits >= 8) { bits -= 8; out[o++] = (acc >> bits) & 0xFF; }
    }
    return out;
  }

  async function gunzip(bytes) {
    if (!('DecompressionStream' in window)) {
      throw new Error('this browser lacks DecompressionStream — use a current ' +
                      'Chrome/Edge/Firefox/Safari to open the export');
    }
    const ds = new DecompressionStream('gzip');
    const stream = new Blob([bytes]).stream().pipeThrough(ds);
    const buf = await new Response(stream).arrayBuffer();
    return new Uint8Array(buf);
  }

  /* BinView: slice typed arrays out of the raw binary buffer (4-byte aligned
     offsets are guaranteed by BinBuilder). */
  class BinView {
    constructor(buffer) {
      this.buffer = buffer;                    // ArrayBuffer
      this.f32 = new Float32Array(buffer);
      this.u32 = new Uint32Array(buffer);
    }
    floats(ref) { return new Float32Array(this.buffer, ref.o, ref.n / 4); }
    indices(ref) { return new Uint32Array(this.buffer, ref.o, ref.n / 4); }
    /* IEEE-754 half bits: the splat RGBA16F textures upload these raw */
    halves(ref) { return new Uint16Array(this.buffer, ref.o, ref.n / 2); }
    raw(ref) { return new Uint8Array(this.buffer, ref.o, ref.n); }
  }

  async function decodeImage(bytes) {
    const bmp = await createImageBitmap(new Blob([bytes], { type: 'image/png' }));
    return bmp;
  }

  /* Load meta + bin from the document (inline scripts, or meta-embedded
   * script + gz sidecar fetched in split mode). */
  async function loadPayload(prog) {
    const metaEl = document.getElementById('mm-meta');
    if (!metaEl) throw new Error('export payload missing from this file');
    prog(0.05, 'Decoding metadata');
    const metaRaw = b64ToBytes(metaEl.textContent.trim());
    prog(0.12, 'Unpacking metadata');
    const meta = JSON.parse(new TextDecoder().decode(await gunzip(metaRaw)));

    let binU8;
    if (meta.bin.src === 'embed') {
      const binEl = document.getElementById('mm-bin');
      prog(0.2, 'Decoding geometry + textures');
      binU8 = b64ToBytes(binEl.textContent.trim());
      prog(0.45, 'Unpacking geometry + textures');
      binU8 = await gunzip(binU8);
    } else {
      prog(0.2, 'Fetching sidecar data');
      const res = await fetch(meta.bin.file);
      if (!res.ok) {
        throw new Error('split export: could not fetch ' + meta.bin.file +
                        ' — the .bin file must sit next to the html');
      }
      binU8 = new Uint8Array(await res.arrayBuffer());
      prog(0.45, 'Unpacking sidecar data');
      binU8 = await gunzip(binU8);
    }
    return { meta, bin: new BinView(binU8.buffer) };
  }

  MM.payload = { loadPayload, BinView, b64ToBytes, gunzip, decodeImage };
})();
