#!/usr/bin/env python3
"""Synthesised soundtrack: dark pad + soft beat + SFX timed to the reel."""
import os, json
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

NQ = 53
if os.environ.get('QUIZ_CONFIG'):
    with open(os.environ['QUIZ_CONFIG']) as fh:
        NQ = int(json.load(fh).get('quiz_candles', 53))
OUT = os.environ.get('AUDIO_OUT', 'audio.wav')
SR = 48000
DUR = 19.8
N = int(SR * DUR)
rng = np.random.default_rng(3)
mixL = np.zeros(N); mixR = np.zeros(N)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[:N - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mixL[i:i + len(sig)] += sig * l * 1.414
    mixR[i:i + len(sig)] += sig * r * 1.414

def tt(d):
    return np.arange(int(d * SR)) / SR

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'highpass', fs=SR, output='sos'), x)

# ---------- instruments
def kick(d=0.45):
    t = tt(d)
    f = 45 + 85 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7.5) + 0.15 * np.exp(-t * 200) * rng.standard_normal(len(t))

def hat(d=0.06):
    t = tt(d)
    return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 70)

def tick(pitch=1.0, d=0.09):
    t = tt(d)
    body = np.sin(2 * np.pi * 2300 * pitch * t) * np.exp(-t * 90)
    clk = hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 400)
    return 0.6 * body + 0.5 * clk

def blip(f0=880, f1=1320, d=0.22):
    t = tt(d)
    f = f0 + (f1 - f0) * (1 - np.exp(-t * 40))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 18) * (1 - np.exp(-t * 900))

def whoosh(d=0.55, rev=False, lo=300, hi=5000):
    t = tt(d)
    n = rng.standard_normal(len(t))
    a, b = lp(n, lo * 2), bp(n, lo, hi)
    x = t / d
    env = np.sin(np.pi * x) ** 2
    mix = (1 - x) * a + x * b
    out = mix * env
    return out[::-1] if rev else out

def riser(d=1.0):
    t = tt(d)
    n = bp(rng.standard_normal(len(t)), 800, 9000)
    return n * (t / d) ** 2.5 * 0.7

def impact(d=1.2):
    t = tt(d)
    sub = np.sin(2 * np.pi * (38 + 30 * np.exp(-t * 6)) * t) * np.exp(-t * 3.2)
    nz = lp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 9)
    return sub + 0.4 * nz

def pad_note(f, d):
    t = tt(d)
    s = np.zeros(len(t))
    for k in range(1, 7):
        for det in (-0.003, 0.003):
            s += np.sin(2 * np.pi * f * k * (1 + det) * t + rng.uniform(0, 6.28)) / k ** 1.6
    a = np.minimum(1, t / 0.6)
    r = np.minimum(1, (d - t) / 0.8)
    return lp(s * a * np.clip(r, 0, 1), 1800)

def midi(m):
    return 440 * 2 ** ((m - 69) / 12)

# ---------- music bed
CHORDS = [[45, 57, 60, 64], [41, 53, 57, 60], [48, 55, 60, 64], [43, 55, 59, 62]]   # Am F C G
cd = 2.85
for k in range(int(np.ceil(DUR / cd))):
    ch = CHORDS[k % 4]
    for j, m in enumerate(ch):
        add(pad_note(midi(m), cd + 0.9), k * cd, 0.055 if j else 0.07, pan=(j - 1.5) * 0.35)

BEAT = 60 / 105
def beat_on(t):
    return (t < 4.45) or (8.4 <= t < 17.85)
b = 0.0
while b < DUR:
    if beat_on(b):
        add(kick(), b, 0.55)
        add(hat(), b + BEAT / 2, 0.10, pan=0.3)
    b += BEAT

# ---------- SFX timed to the picture
for i in range(NQ):                         # candles building
    add(tick(1.6 + (i % 5) * 0.06, 0.04), 0.05 + i * (4.24 / NQ), 0.045, pan=-0.6 + 1.2 * i / max(1, NQ - 1))
add(riser(0.9), 3.6, 0.35)
for t0 in (4.50, 8.00, 8.45, 11.10, 14.20):
    add(whoosh(0.55), t0 - 0.05, 0.38)
add(whoosh(0.75), 16.50, 0.45)
add(impact(), 5.0, 0.55)
for k, t0 in enumerate((5.0, 6.0, 7.0)):  # 3 s countdown
    add(tick(1.0, 0.12), t0, 0.55)
    add(tick(0.75, 0.10), t0 + 0.5, 0.30)
add(blip(660, 990), 7.95, 0.35)
for k in range(3):                           # circles
    add(blip(990, 1480, 0.18), 8.75 + 0.3 * k, 0.22, pan=-0.4 + 0.4 * k)
add(blip(520, 780), 11.5, 0.28)
add(blip(620, 930), 14.55, 0.28)
add(riser(0.7), 16.0, 0.3)
add(impact(1.4), 16.7, 0.5)
for i in range(10):                          # breakout candles
    add(blip(700 + 70 * i, 1000 + 90 * i, 0.12), 16.7 + i * 0.055, 0.10)
add(whoosh(1.6, rev=True, lo=200, hi=3000), 17.9, 0.45)

# ---------- master
mix = np.stack([mixL, mixR], 1)
fade = np.ones(N); fl = int(0.25 * SR)
fade[-fl:] = np.linspace(1, 0, fl)
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) / 0.89
wavfile.write(OUT, SR, (mix * 32767).astype(np.int16))
print(OUT, mix.shape)
