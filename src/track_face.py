#!/usr/bin/env python3
"""Track the creator's face in the hook video (for the circular face-cam bubble).

  python3 <repo>/src/track_face.py in/hook.mp4 0.45 8.0   -> face_track.json
args: video, start (= HOOK_T0 in compose.py), duration (cover the hook + countdown)
Writes one [cx, cy, face_width] per output frame in 1080x1920 coordinates, smoothed.
Needs haarcascade_frontalface_default.xml next to this script (get_haar_cascade.sh).
"""
import sys, os, json, subprocess
import numpy as np, cv2

video, start, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
W, H = 360, 640                    # detect at 1/3 size, scale results x3
here = os.path.dirname(os.path.abspath(__file__))
cas = cv2.CascadeClassifier(os.path.join(here, 'haarcascade_frontalface_default.xml'))
if cas.empty():
    sys.exit('missing haarcascade_frontalface_default.xml - run get_haar_cascade.sh')
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(start), '-t', str(dur), '-i', video,
                      '-vf', f'scale={W}:{H}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
res = []
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H:
        break
    g = np.frombuffer(b, np.uint8).reshape(H, W)
    f = cas.detectMultiScale(g, 1.1, 5, minSize=(30, 30))
    res.append(list(max(f, key=lambda r: r[2] * r[3])) if len(f) else None)
print('frames', len(res), 'missed', sum(r is None for r in res))
arr = np.array([[r[0] + r[2] / 2, r[1] + r[3] / 2, r[2]] if r is not None else [np.nan] * 3 for r in res], float)
for c in range(3):                                   # fill misses
    col = arr[:, c]; idx = np.arange(len(col)); good = ~np.isnan(col)
    arr[:, c] = np.interp(idx, idx[good], col[good])
k = 15                                               # 0.5 s moving average
# CUTS="4.13,..." = jump cuts in the SOURCE video (s); smooth each shot on its own so the track snaps at a cut
cuts = [int(round((float(c) - start) * 30)) for c in os.environ.get('CUTS', '').split(',') if c.strip()]
bounds = [0] + [c for c in cuts if 0 < c < len(arr)] + [len(arr)]
def smooth(a):
    return np.convolve(np.pad(a, k // 2, mode='edge'), np.ones(k) / k, 'valid')
sm = np.concatenate([np.stack([smooth(arr[a:b, c]) for c in range(3)], 1) for a, b in zip(bounds, bounds[1:]) if b > a]) * 3.0
json.dump(sm.round(2).tolist(), open('face_track.json', 'w'))
print('face_track.json written')
