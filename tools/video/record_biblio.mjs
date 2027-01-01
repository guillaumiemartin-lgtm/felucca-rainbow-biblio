// SPDX-License-Identifier: GPL-3.0-only
// The song library's how-to, played on the browser build: node record_biblio.mjs felucca.wasm OUT
// OUT/screen.raw (240 x 240 RGB565 a frame, 30 fps), OUT/state.json (buttons, keys, lights, caption), OUT/audio.f32
import fs from "fs";
const wasm = fs.readFileSync(process.argv[2]), out = process.argv[3];
const B = { HOME: 6, SAVE: 7, SEQ: 9, PLAY: 10, REC: 11, OCTDN: 12, OCTUP: 13 }, EN = { SELECT: 0, PRESETS: 2 };
const fv = fs.openSync(out + "/screen.raw", "w"), fa = fs.openSync(out + "/audio.f32", "w"), state = [];
let e, cap = "", on = false, samples = 0, frames = 0, btn = 0, keys = 0, hold = null, turn = 0, fade = 0;
const boot = async (nor) => {
  e = (await WebAssembly.instantiate(wasm, {})).instance.exports; e._initialize();
  if (nor) new Uint8Array(e.memory.buffer, e.web_nor(), e.web_nor_size()).set(nor); else e.web_nor_erase();
  e.web_boot(); e.web_master(1023);
};
const run = (ms) => {
  for (let t = 0; t < ms * 44.1; t += 128) {
    e.web_render(128);
    if (!on) continue;
    const l = new Float32Array(e.memory.buffer, e.web_out_l(), 128), r = e.web_out_r ? new Float32Array(e.memory.buffer, e.web_out_r(), 128) : l, a = new Float32Array(256);
    for (let i = 0; i < 128; i++) { a[2 * i] = l[i]; a[2 * i + 1] = r[i]; }
    fs.writeSync(fa, Buffer.from(a.buffer)); samples += 128;
    while (samples >= (frames + 1) * 1470) {
      fs.writeSync(fv, Buffer.from(new Uint8Array(e.memory.buffer, e.web_screen(), 115200)));
      state.push({ b: btn, k: keys, lb: e.web_lit_buttons(), lk: e.web_lit_keys(), c: cap, h: hold ? [hold.b, Math.min(1, (samples - hold.s) / 44.1 / hold.ms)] : 0, t: turn });
      frames++;
    }
  }
};
const say = (t) => { cap = t; };
const tap = (b, after = 350, ms = 160) => { btn = 1 << b; e.web_buttons(btn); run(ms); btn = 0; e.web_buttons(0); run(after); };
const holdb = (b, after = 300) => { btn = 1 << b; hold = { b, s: samples, ms: 2000 }; e.web_buttons(btn); run(2150); btn = 0; hold = null; e.web_buttons(0); run(after); };
const key = (k, ms = 190, after = 130) => { keys = 1 << k; e.web_keys(keys); run(ms); keys = 0; e.web_keys(0); run(after); };
const knob = (n) => { for (let i = 0; i < n; i++) { turn++; e.web_enc(EN.PRESETS, 1); run(240); } };
const off = (f) => { const o = on; on = false; f(); on = o; };
const TWINKLE = [7, 7, 14, 14, 16, 16, 14], JACQUES = [7, 9, 11, 7, 7, 9, 11, 7], JOY = [11, 11, 12, 14, 14, 12, 11, 9];

await boot(); run(1500); key(12); run(6000); tap(B.SAVE); holdb(B.REC); e.web_enc(EN.SELECT, 8); run(200); tap(B.SAVE); run(2500);
on = true;
say("Tap *SAVE* to write a song."); run(1500); tap(B.SAVE, 900);
say("Each key writes a note."); for (const k of TWINKLE) key(k, 210, 190); run(700);
say("Hold *SAVE* for 2 seconds.\nBiblio puts the song away in a book."); run(1500); holdb(B.SAVE, 3000);
say("For another song, tap *SAVE* to go back to writing,\nthen hold *REC* for 2 seconds."); run(1700); tap(B.SAVE, 900); holdb(B.REC, 900);
say("You can turn *PRESETS* for another friend."); run(700); knob(4); run(600);
say("Write it, and hold *SAVE* again."); for (const k of JACQUES) key(k, 170, 90); run(300); holdb(B.SAVE, 1600);
off(() => { tap(B.SAVE); holdb(B.REC); for (let i = 0; i < 17; i++) { e.web_enc(EN.PRESETS, 1); run(60); } for (const k of JOY) key(k); holdb(B.SAVE, 2500); });
say("Eight books fit on the shelf.\nEach one has the color of its key, and the friend who plays it."); run(4200);
say("Press a book's key. It becomes a wagon, and its song plays."); run(1300); key(7); run(2600);
say("Press more keys to make the train longer."); key(9); run(700); key(11); run(1500);
say("The songs play one after another, then start again."); { const t0 = e.web_kid_lib() >>> 16 & 255; let moved = 0, was = t0; for (let i = 0; i < 1400 && moved < 3; i++) { run(10); const p = e.web_kid_lib() >>> 16 & 255; if (p !== was) { moved++; was = p; } } run(1500); }
say("*PLAY* stops the train, and starts it."); run(500); tap(B.PLAY, 1300); tap(B.PLAY, 1700); tap(B.PLAY, 500);
say("*HOME* takes the last wagon off."); run(900); tap(B.HOME, 1300);
say("To change a song, choose its book with *OCT-* or *OCT+*\nand tap *SAVE*."); run(1500); tap(B.OCTDN, 600); tap(B.SAVE, 250); tap(B.OCTDN, 1700);
say("What you change is kept in the book."); run(300); for (let i = 0; i < 2; i++) tap(B.OCTDN, 300); key(14); run(1100); holdb(B.SAVE, 900);
say("To delete a song, choose its book\nand hold *REC* for 2 seconds."); run(1500); while ((e.web_kid_lib() >>> 4 & 15) !== 2) tap(B.OCTUP, 500); holdb(B.REC, 1900);
run(200); const nor = new Uint8Array(e.memory.buffer, e.web_nor(), e.web_nor_size()).slice();
state.push({ cut: 1 }); state.pop();
on = false; await boot(nor); on = true;
say("Switch the FM-1 off and on. The songs are still there."); run(3200); off(() => run(3500)); holdb(B.SAVE, 1500);
say("And *PLAY* starts the train again."); run(600); tap(B.PLAY, 3000); state[state.length - 1].end = 1; say(""); run(7000);
fs.writeFileSync(out + "/state.json", JSON.stringify(state)); console.log(frames, (frames / 30).toFixed(1) + " s", "books", [...Array(8).keys()].map((i) => e.web_kid_book(i)).join(""));
