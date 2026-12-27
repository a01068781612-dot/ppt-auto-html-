#!/usr/bin/env python3
"""브이로그용 밝고 경쾌한 BGM을 코드로 합성 (저작권 없음). 128BPM, C장조, C-G-Am-F.
사용: python3 이스크립트.py <출력.wav> <길이초> [드롭시작초]"""
import sys, numpy as np, soundfile as sf
OUT, DUR = sys.argv[1], float(sys.argv[2]); DROP = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
SR, BPM = 48000, 128; B = 60 / BPM; N = int(DUR * SR); mix = np.zeros((N, 2)); rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(d * SR)) / SR
def add(at, y, g=1.0, pan=0.0):
    i = int(at * SR); n = min(len(y), N - i)
    if n <= 0: return
    mix[i:i + n, 0] += y[:n] * g * (1 - pan) ; mix[i:i + n, 1] += y[:n] * g * (1 + pan)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick():
    t = t_(.35); f = 50 + 110 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def clap():
    t = t_(.25); n = rng.normal(0, 1, len(t)); e = np.exp(-t * 22) + .5 * np.exp(-np.maximum(t - .012, 0) * 30) * (t > .012)
    return np.convolve(n, np.ones(6) / 6, "same") * e * .5
def hat(d=.05):
    t = t_(d); n = rng.normal(0, 1, len(t)); n = n - np.convolve(n, np.ones(4) / 4, "same"); return n * np.exp(-t * 70) * .35
def pluck(m, d=.28):
    t = t_(d); f = hz(m); y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 6)); return y * np.exp(-t * 11) * .22
def bass(m, d):
    t = t_(d); f = hz(m); y = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t); return y * np.minimum(1, t * 80) * np.exp(-t * 3) * .5
def bell(m, d=.5):
    t = t_(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t) + .2 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 6) * .16
CH = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]   # C G Am F
MEL = [76, 79, 81, 79, 76, 74, 76, None, 74, 76, 79, 76, 74, 72, 74, None]
bar = 4 * B; nb = int(DUR / bar) + 1
for b in range(nb):
    T = b * bar; root, ch = CH[b % 4]; full = b >= 2; drop = T >= DROP
    for k in range(4):
        add(T + k * B, kick(), .9 if full else .0)
        if k in (1, 3): add(T + k * B, clap(), .8 if full else .3)
        for h in range(4): add(T + k * B + h * B / 4, hat(), (.5 if h % 2 else .25) if full else .15, .3)
        add(T + k * B + B / 2, sum(pluck(m) for m in ch), 1.0, -.2)
        for e in range(2): add(T + k * B + e * B / 2, bass(root - 12 + (12 if e else 0) * (k % 2), B / 2 * .9), .9 if full else .4)
    if full:
        for j, m in enumerate(MEL[(b % 2) * 8:(b % 2) * 8 + 8]):
            if m: add(T + j * B / 2, bell(m + (12 if drop else 0)), 1.1 if drop else .8, .25)
mix = np.tanh(mix * 1.2); mix /= np.max(np.abs(mix)) / .9
f = int(1.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
sf.write(OUT, mix, SR); print(OUT, DUR)
