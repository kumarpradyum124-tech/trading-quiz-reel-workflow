#!/usr/bin/env python3
"""Soundtrack for the voice-driven reel: voiceover + soft ducked music + SFX on the picture's cues."""
import json, os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
TLN = json.load(open('timeline.json'))
END = TLN['END']
N = int(SR * END) + SR
rng = np.random.default_rng(5)

def load(path, gain_db=0.0):
    sr, x = wavfile.read(path)
    x = x.astype(np.float32) / 32768
    if x.ndim > 1:
        x = x.mean(1)
    return x * 10 ** (gain_db / 20)

def place(buf, sig, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    sig = sig[:len(buf) - i]
    buf[i:i + len(sig)] += sig * gain

def tt(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'highpass', fs=SR, output='sos'), x)

def kick(d=0.4):
    t = tt(d); f = 45 + 80 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
def hat(d=0.05):
    t = tt(d); return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 80)
def tick(pitch=1.0, d=0.1):
    t = tt(d)
    return 0.6 * np.sin(2 * np.pi * 2300 * pitch * t) * np.exp(-t * 90) + \
           0.5 * hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 400)
def blip(f0=880, f1=1320, d=0.22):
    t = tt(d); f = f0 + (f1 - f0) * (1 - np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) * (1 - np.exp(-t * 900))
def whoosh(d=0.55, rev=False, lo=300, hi=5000):
    t = tt(d); n = rng.standard_normal(len(t)); x = t / d
    out = ((1 - x) * lp(n, lo * 2) + x * bp(n, lo, hi)) * np.sin(np.pi * x) ** 2
    return out[::-1] if rev else out
def riser(d=1.0):
    t = tt(d); return bp(rng.standard_normal(len(t)), 800, 9000) * (t / d) ** 2.5 * 0.7
def impact(d=1.2):
    t = tt(d)
    return np.sin(2 * np.pi * (38 + 30 * np.exp(-t * 6)) * t) * np.exp(-t * 3.2) + \
           0.4 * lp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 9)
def chime():
    out = np.zeros(int(0.9 * SR))
    for k, f in enumerate((784, 1175)):
        t = tt(0.9 - 0.12 * k)
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5)
        i = int(0.12 * k * SR); out[i:i + len(s)] += s
    return out
def pad_note(f, d):
    t = tt(d); s = np.zeros(len(t))
    for k in range(1, 6):
        for det in (-0.003, 0.003):
            s += np.sin(2 * np.pi * f * k * (1 + det) * t + rng.uniform(0, 6.28)) / k ** 1.7
    env = np.minimum(1, t / 0.7) * np.clip((d - t) / 0.9, 0, 1)
    return lp(s * env, 1600)
def midi(m): return 440 * 2 ** ((m - 69) / 12)

# ---------------- voice
voice = np.zeros(N, np.float32)
place(voice, load('voice/hook.wav', float(os.environ.get('HOOK_GAIN_DB', 2.7))), 0.0)   # quieter outdoor hook (L9)
for k, key in (('clip2', 'V2'), ('clip3', 'V3'), ('clip4', 'V4'), ('clip5', 'V5')):
    place(voice, load(f'voice/{k}.wav'), TLN[key])

# ---------------- music bed (soft pad + light beat), ducked under the voice
music = np.zeros(N)
CH = [[45, 57, 60, 64], [41, 53, 57, 60], [48, 55, 60, 64], [43, 55, 59, 62]]
cd = 60 / 92 * 4
k = 0
while k * cd < END + 1:
    for j, m in enumerate(CH[k % 4]):
        place(music, pad_note(midi(m), cd + 0.9), k * cd, 0.06 if j else 0.075)
    k += 1
beat = 60 / 92
b = 0.0
while b < END:
    if b > 1.0:
        place(music, kick(), b, 0.30)
        place(music, hat(), b + beat / 2, 0.06)
    b += beat
music /= np.sqrt(np.mean(music[:int(END * SR)] ** 2)) / 10 ** (-27 / 20)   # ~-27 dBFS RMS bed
env = np.abs(voice)
a_att, a_rel = np.exp(-1 / (0.03 * SR)), np.exp(-1 / (0.35 * SR))
sm = np.zeros_like(env); acc = 0.0
step = 48                                  # envelope follower at 1 kHz then upsampled
ds = env[::step]
out = np.zeros_like(ds)
aa, ar = np.exp(-1 / (0.03 * 1000)), np.exp(-1 / (0.35 * 1000))
for i, e in enumerate(ds):
    acc = aa * acc + (1 - aa) * e if e > acc else ar * acc + (1 - ar) * e
    out[i] = acc
sm = np.repeat(out, step)[:N]
duck = 1 - 0.62 * np.clip(sm / 0.04, 0, 1)            # about -8.5 dB under speech
music *= duck
fade = np.ones(N); fi = int(0.4 * SR); fo = int(1.2 * SR); ei = int(END * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[ei - fo:ei] = np.linspace(1, 0, fo); fade[ei:] = 0
music *= fade

# ---------------- SFX on picture cues
sfx = np.zeros(N)
place(sfx, whoosh(0.6, lo=250, hi=4000), TLN.get('V_AUR', 1.15) - 0.05, 0.10)                 # face -> bubble
for i in range(53):                                                  # candles building
    place(sfx, tick(1.6 + (i % 5) * 0.06, 0.035), TLN.get('build0', 1.35) + i * TLN.get('build_span', 1.45) / 53, 0.016)
place(sfx, riser(0.7), TLN['cams'][0][0] - 0.65, 0.07)
for (t0, t1, a, b) in TLN['cams']:
    place(sfx, whoosh(0.5), t0 - 0.05, 0.08)
place(sfx, impact(), TLN['cams'][0][1], 0.16)
if TLN.get('full_in', 1e9) < TLN['END']:                              # full-chart opening: profile bars grow, then the POC
    place(sfx, whoosh(0.7, lo=400, hi=3000), TLN['full_in'], 0.08)
    place(sfx, blip(620, 930, 0.25), TLN['full_poc'], 0.10)
for d in range(3):                                                   # 3-2-1 countdown
    place(sfx, tick(1.0, 0.12), TLN['CD0'] + d, 0.22)
    place(sfx, tick(0.75, 0.1), TLN['CD0'] + d + 0.5, 0.10)
place(sfx, blip(660, 990), TLN['CD_END'], 0.14)
for k, tc in enumerate(TLN['circles']):
    place(sfx, blip(990, 1480, 0.18), tc, 0.08)
if len(TLN.get('pattern_labels', [])) > 1:                           # several named zones on one chart
    for tc in TLN['fvg']:
        place(sfx, blip(520, 780), tc, 0.08)
    for tc in TLN['pattern_labels'][1:]:
        place(sfx, blip(700, 1050), tc, 0.10)
place(sfx, blip(520, 780), TLN.get('liq_box', TLN['V4'] + 0.35), 0.08)   # zone-2 box
place(sfx, blip(700, 1050), TLN['T_PATTERN'], 0.10)
if TLN.get('fvg_flip', 1e9) < TLN['END']:                                # zone changes colour (breaker block)
    place(sfx, blip(440, 1100, 0.3), TLN['fvg_flip'], 0.10)
if TLN.get('vp', 1e9) < TLN['END']:                                      # volume profile: bars grow, then the POC
    place(sfx, whoosh(0.7, lo=400, hi=3000), TLN['vp'] - 0.05, 0.08)
    place(sfx, blip(620, 930, 0.25), TLN['vp_poc'], 0.10)
place(sfx, impact(1.4), TLN['brk0'], 0.18)
for i in range(10):
    place(sfx, blip(700 + 70 * i, 1000 + 90 * i, 0.12), TLN['brk0'] + i * 0.09, 0.035)
place(sfx, chime(), TLN['T_ANSWER'], 0.12)
place(sfx, blip(880, 1320, 0.15), TLN['T_COMMENT'], 0.05)
for _k in ('T_WHY', 'T_RULE'):            # short structure: why card, rule card
    if TLN.get(_k, 1e9) < TLN['END']:
        place(sfx, blip(760, 1140, 0.15), TLN[_k], 0.05)
place(sfx, blip(990, 1480, 0.15), TLN['T_FOLLOW'], 0.05)
sfx *= duck * 0.6 + 0.4                                               # SFX dip a little under speech

MUSIC = float(os.environ.get('MUSIC', '1'))   # MUSIC=0: no background music (voice + SFX only)
mix = voice + MUSIC * music.astype(np.float32) + sfx.astype(np.float32)
mix = mix[:int(END * SR)]
pk = np.max(np.abs(mix))
if pk > 0.97:
    mix *= 0.97 / pk
wavfile.write('mix_raw.wav', SR, (mix * 32767).astype(np.int16))

# master to -14 LUFS / -1.5 dBTP (two-pass loudnorm)
r = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', 'mix_raw.wav', '-af',
                    'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True)
m = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
ln = ('loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:'
      'measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}').format(**m)
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', 'mix_raw.wav', '-af',
                ln + ',aresample=48000', '-ac', '2', 'mix.wav'], check=True)
print('mix.wav', round(len(mix) / SR, 2), 's; input loudness', m['input_i'])
