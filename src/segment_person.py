#!/usr/bin/env python3
"""Person mask for the "break the frame" bubble (the creator pops out of the circle).

  python3 <repo>/src/segment_person.py in/hook.mp4 <HOOK_T0> <dur> models/selfie_multiclass.tflite
Writes person_masks.npy (whole person) and popout_masks.npy (hair + face + skin + accessories: head,
arms and hands, no clothes, so the shirt/shoulders stay inside the bubble): uint8 (frames, 480, 270), 0..255, one per output frame from HOOK_T0,
in the same 9:16 frame as the hook video scaled to 1080x1920 (so x4 to get output pixels).

Model: MediaPipe selfie_multiclass_256x256 (storage.googleapis.com/mediapipe-models/... is
reachable; Hugging Face is not). pip install mediapipe (PyPI wheel, no bundled models).
"""
import os, sys, subprocess
import numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

video, start, dur, model = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
HEAD_ONLY = os.environ.get('HEAD_ONLY') == '1'   # HEAD_ONLY=1: pop-out mask = hair + face only
W, H = 540, 960                        # segment at half size
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=model), output_confidence_masks=True))
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(start), '-t', str(dur), '-i', video,
                      '-vf', f'scale={W}:{H}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
out, pop = [], []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        break
    rgb = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    bg = r.confidence_masks[0].numpy_view()          # class 0 = background
    m = np.clip(1.0 - bg, 0, 1)
    m = cv2.resize(m, (270, 480), interpolation=cv2.INTER_AREA)
    out.append((m * 255).astype(np.uint8))
    cm = r.confidence_masks                          # 1 hair, 2 body skin, 3 face skin, 4 clothes, 5 other (bracelets, watch)
    pm = np.clip(cm[1].numpy_view() + cm[2].numpy_view() + cm[3].numpy_view() + cm[5].numpy_view(), 0, 1)
    if HEAD_ONLY:                                    # hair + face skin: only the head breaks out, no hands
        pm = np.clip(cm[1].numpy_view() + cm[3].numpy_view(), 0, 1)
    pop.append((cv2.resize(pm, (270, 480), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8))
def tsmooth(arr):                                     # 3-frame smoothing against edge flicker
    a32 = arr.astype(np.float32)
    sm = a32.copy()
    sm[1:-1] = (a32[:-2] + 2 * a32[1:-1] + a32[2:]) / 4
    return sm.astype(np.uint8)
np.save('popout_masks.npy', tsmooth(np.stack(pop)))
arr = np.stack(out)
# light temporal smoothing (3 frames) against edge flicker
a32 = arr.astype(np.float32)
sm = a32.copy()
sm[1:-1] = (a32[:-2] + 2 * a32[1:-1] + a32[2:]) / 4
np.save('person_masks.npy', sm.astype(np.uint8))
print('frames', len(arr), 'mean coverage %.3f' % (arr.mean() / 255))
import os; os._exit(0)   # skip MediaPipe's noisy shutdown at interpreter exit
