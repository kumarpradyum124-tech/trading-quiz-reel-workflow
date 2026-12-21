#!/usr/bin/env python3
"""Clean, level and tighten the voice recordings; report speech segments.

Writes voice/<name>.wav (48 kHz mono) and voice/segments.json with, per piece,
its duration and the speech segments [start, end] in the tightened timing.
"""
import json, os, subprocess
import numpy as np
from scipy.io import wavfile

SR = 48000
IN = 'in'
OUT = 'voice'
os.makedirs(OUT, exist_ok=True)

PIECES = {
    # name: (source, start, end or None)
    'hook': ('hook.mp4', float(os.environ.get('HOOK_SS', 0.45)), float(os.environ.get('HOOK_TO', 4.85))),
    'clip2': ('clip2.m4a', 0.0, None),
    'clip3': ('clip3.m4a', 0.0, None),
    'clip4': ('clip4.m4a', 0.0, None),
    'clip5': ('clip5.m4a', 0.0, None),
}
CLEAN = 'highpass=f=85,afftdn=nf=-28,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2'
MAX_GAP = float(os.environ.get('MAX_GAP', 0.40))   # longest pause kept inside a clip (s); 0.30 for ElevenLabs clips (L35)
TEMPO = 1.10       # explanation clips play 10% faster (pitch kept)

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)

def loudnorm(src, dst, ss, to, tempo=1.0):
    pre = f'atempo={tempo},' if tempo != 1.0 else ''
    trim = ['-ss', str(ss)] + (['-to', str(to)] if to else [])
    r = run(['ffmpeg', '-hide_banner', '-y'] + trim + ['-i', src, '-vn', '-ac', '1', '-ar', str(SR),
             '-af', pre + CLEAN + ',loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'])
    j = r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1]
    m = json.loads(j)
    ln = ('loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:'
          'measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}').format(**m)
    run(['ffmpeg', '-hide_banner', '-y'] + trim + ['-i', src, '-vn', '-ac', '1', '-ar', str(SR),
         '-af', pre + CLEAN + ',' + ln + ',aresample=' + str(SR), '-c:a', 'pcm_s16le', dst])

def speech_segments(x, thr_db=-38.0, min_sil=0.28, min_speech=0.08):
    w = int(0.02 * SR)
    n = len(x) // w
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[i * w:(i + 1) * w] ** 2)) + 1e-9) for i in range(n)])
    on = e > thr_db
    segs, i = [], 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            segs.append([i * w / SR, j * w / SR])
            i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_sil:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [s for s in merged if s[1] - s[0] >= min_speech]

def tighten(x, segs, lead=0.12, tail=0.35, keep=MAX_GAP):
    """Cut long pauses down to `keep` s; returns new audio and new segments."""
    fade = int(0.015 * SR)
    parts, new_segs, cur = [], [], 0.0
    def take(a, b):
        nonlocal cur
        a, b = max(0, int(a * SR)), min(len(x), int(b * SR))
        y = x[a:b].copy()
        if len(y) > 2 * fade:
            y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
        parts.append(y)
        cur += len(y) / SR
    start = max(0.0, segs[0][0] - lead)
    for k, (a, b) in enumerate(segs):
        seg_start_new = cur + (a - start)
        if k + 1 < len(segs):
            gap = segs[k + 1][0] - b
            end = b + (gap if gap <= keep else keep / 2)
        else:
            end = min(len(x) / SR, b + tail)
        take(start, end)
        new_segs.append([round(seg_start_new, 3), round(seg_start_new + (b - a), 3)])
        if k + 1 < len(segs):
            gap = segs[k + 1][0] - b
            start = end if gap <= keep else segs[k + 1][0] - keep / 2
    return np.concatenate(parts), new_segs

info = {}
for name, (src, ss, to) in PIECES.items():
    tmp = os.path.join(OUT, name + '_ln.wav')
    loudnorm(os.path.join(IN, src), tmp, ss, to, 1.0 if name == 'hook' else TEMPO)
    sr, x = wavfile.read(tmp)
    x = x.astype(np.float32) / 32768
    segs = speech_segments(x)
    if name == 'hook':          # keep the hook untouched: its timing drives the picture
        y, nsegs = x, [[round(a, 3), round(b, 3)] for a, b in segs]
    else:
        y, nsegs = tighten(x, segs)
    wavfile.write(os.path.join(OUT, name + '.wav'), SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    info[name] = {'dur': round(len(y) / SR, 3), 'segments': nsegs,
                  'orig_dur': round(len(x) / SR, 3)}
    print(name, info[name]['orig_dur'], '->', info[name]['dur'], nsegs)
json.dump(info, open(os.path.join(OUT, 'segments.json'), 'w'), indent=1)
