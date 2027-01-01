#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""record_biblio.mjs's recording as a 1280 x 720 film with its captions: compose_biblio.py OUT FILM.mp4 [--stills a,b,c]"""
import json, subprocess, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
O, film = sys.argv[1], sys.argv[2]
W, H, FPS = 1280, 720, 30
BG, PANEL, P2, INK, SOFT, YEL, PUR = (36, 24, 48), (47, 32, 64), (58, 40, 80), (255,) * 3, (214, 196, 236), (255, 216, 46), (150, 88, 226)
BAND = [(236, 52, 64), (255, 140, 30), (255, 216, 46), (80, 200, 90), (56, 128, 244), (150, 88, 226)]
NOTE = {7: (236, 40, 52), 9: (255, 140, 24), 11: (250, 214, 40), 12: (130, 212, 60), 14: (30, 176, 150), 16: (146, 84, 226), 18: (244, 84, 180), 19: (236, 40, 52)}
NAMES = {7: "C", 9: "D", 11: "E", 12: "F", 14: "G", 16: "A", 18: "B", 19: "C"}
font = lru_cache(None)(lambda s, w="SemiBold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s))
st = json.load(open(f"{O}/state.json")); scr = np.memmap(f"{O}/screen.raw", "<u2", "r").reshape(-1, 240, 240)
WHITE = [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 24, 26]; BLACK = [1, 3, 5, 8, 10, 13, 15, 17, 20, 22, 25]; AFTER = [0, 1, 2, 4, 5, 7, 8, 9, 11, 12, 14]
BT = {6: ("HOME", 0), 7: ("SAVE", 1), 8: ("ARP", 2), 9: ("SEQ", 3), 10: ("PLAY", 4), 11: ("REC", 5)}
X0, PITCH = 596, 39

def words(d, text, y, size, mid=W // 2):
    for line in text.split("\n"):
        parts = [(p, i % 2) for i, p in enumerate(line.split("*")) if p]
        x = mid - sum(d.textlength(p, font(size, "Bold" if b else "SemiBold")) for p, b in parts) / 2
        for p, b in parts:
            f = font(size, "Bold" if b else "SemiBold"); d.text((x, y), p, font=f, fill=YEL if b else INK); x += d.textlength(p, f)
        y += int(size * 1.35)

def base():
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for i, c in enumerate(BAND): d.rectangle((i * W / 6, 0, (i + 1) * W / 6, 9), fill=c)
    return im, d

@lru_cache(64)
def panel(b, k, lb, lk, cap, turn):
    im, d = base()
    d.rounded_rectangle((48, 38, 560, 550), 26, fill=(14, 10, 18))
    d.rounded_rectangle((580, 38, 1236, 550), 26, fill=PANEL)
    d.text((632, 56), "PRESETS", font=font(15), fill=SOFT, anchor="ma"); cx, cy = 632, 108
    moving = turn & 1024; a = (turn & 1023) * 0.5
    d.ellipse((cx - 27, cy - 27, cx + 27, cy + 27), fill=YEL if moving else P2, outline=PUR, width=2)
    d.line((cx, cy, cx + 24 * np.sin(a), cy - 24 * np.cos(a)), fill=BG if moving else INK, width=4)
    def button(x, y, w, h, name, bit):
        down, lit = b >> bit & 1, lb >> bit & 1
        green = bit == 10 and lb >> 14 & 1
        d.rounded_rectangle((x, y, x + w, y + h), 12, fill=YEL if down else (95, 224, 138) if green else (255, 244, 214) if lit else P2, outline=INK if down else None, width=4)
        d.text((x + w / 2, y + h / 2), name, font=font(19, "Bold"), fill=BG if down or lit or green else (255, 120, 120) if bit == 11 else INK, anchor="mm")
    button(990, 82, 100, 52, "OCT-", 12); button(1106, 82, 100, 52, "OCT+", 13)
    for bit, (n, i) in BT.items(): button(X0 + i * 104, 160, 94, 62, n, bit)
    def keyb(x, y, i):
        down, lit = k >> i & 1, lk >> i & 1
        d.rounded_rectangle((x - 15, y, x + 15, y + 112), 15, fill=YEL if down else (18, 12, 24), outline=INK if down else P2, width=3 if down else 2)
        d.rounded_rectangle((x - 3, y + 14, x + 3, y + 98), 3, fill=BG if down else NOTE.get(i, INK) if lit else (86, 74, 104))
    for i, kk in enumerate(WHITE): keyb(X0 + 20 + i * PITCH, 388, kk)
    for a_, kk in zip(AFTER, BLACK): keyb(X0 + 20 + (a_ + .5) * PITCH, 262, kk)
    for i, kk in enumerate(WHITE):
        if kk in NAMES: d.text((X0 + 20 + i * PITCH, 522), NAMES[kk], font=font(20, "Bold"), fill=NOTE[kk] if kk != 16 else (184, 134, 255), anchor="mm")
    n = cap.count("\n"); words(d, cap, 592 if n else 616, 34)
    return im

def frame(i):
    s = st[i]; moving = any(st[j]["t"] != s["t"] for j in range(max(0, i - 6), i))
    im = panel(s["b"], s["k"], s["lb"], s["lk"], s["c"], s["t"] | (1024 if moving else 0)).copy()
    v = scr[i].byteswap().astype(np.uint16)
    rgb = np.stack([(v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31], -1).astype(np.uint8)
    im.paste(Image.fromarray(rgb.repeat(2, 0).repeat(2, 1)), (64, 54))
    if s["h"]:
        bit, p = s["h"]; x = X0 + BT[bit][1] * 104; d = ImageDraw.Draw(im)
        d.rounded_rectangle((x, 230, x + 94, 240), 5, fill=P2); d.rounded_rectangle((x, 230, x + max(10, 94 * p), 240), 5, fill=YEL)
    return im

def card(lines, pic=True):
    im, d = base()
    if pic:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import gen_kid_art as g
        m = g.librarian().im.convert("RGBA"); m = m.resize((m.width * 6, m.height * 6), 0); bb = m.getbbox(); m = m.crop(bb); im.paste(m, ((W - m.width) // 2, 66), m)
    y = 66 + 300
    for t, size in lines: words(d, t, y, size); y += int(size * 1.35) + 12
    return im
TITLE = card([("Biblio, a song library", 58), ("for Rainbow mode on the FM-1", 34), ("Rainbow mode is by Josh Bartlett. This is a fork of it.", 24)])
END = card([("Keep eight songs. Play them as a train.", 46), ("github.com/guillaumiemartin-lgtm/felucca-rainbow-biblio", 30), ("Rainbow mode by Josh Bartlett, on Felucca by Leo Kuroshita. Free, GPL-3.0.", 24)])
end = next(i for i, s in enumerate(st) if s.get("end"))
if "--stills" in sys.argv:
    k = [int(x) for x in sys.argv[-1].split(",")]; ims = [TITLE] + [frame(i) for i in k] + [END]
    sh = Image.new("RGB", (3 * 860, (len(ims) + 2) // 3 * 490), "white")
    for i, m in enumerate(ims): sh.paste(m.resize((850, 478), Image.LANCZOS), (i % 3 * 860, i // 3 * 490))
    sh.save(f"{O}/stills.png"); sys.exit()
T = 90; n = len(st); pad = T / FPS
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", "44100", "-ac", "2", "-i", f"{O}/audio.f32",
    "-af", f"adelay={int(pad * 1000)}:all=1,loudnorm=I=-18:TP=-2:LRA=11,aresample=44100,afade=t=out:st={(T + n) / FPS - 2}:d=2", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-t", f"{(T + n) / FPS}", f"{O}/part.mp4"], stdin=subprocess.PIPE)
first = frame(0)
for i in range(T): ff.stdin.write((Image.blend(TITLE, first, (i - T + 12) / 12) if i > T - 12 else TITLE).tobytes())
for i in range(n):
    a = min(1, max(0, (i - end) / 15)); ff.stdin.write((END if a == 1 else Image.blend(frame(i), END, a) if a else frame(i)).tobytes())
ff.stdin.close(); assert ff.wait() == 0
import os; os.replace(f"{O}/part.mp4", film); print(film, os.path.getsize(film))
