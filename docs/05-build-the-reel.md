# 05: Building and editing the reel

Everything is drawn in code: no editor and no stock footage.
- **cairo** draws the shapes.
- **Pillow** renders the text.
- **OpenCV** does the glow, face tracking and compositing.
- **numpy/scipy** synthesise the music and sound effects.
- **ffmpeg** handles decoding, audio cleanup, loudness, encoding and muxing.

The pipeline has two layers:
- `src/render.py`: the **chart engine**. It draws candles, a camera, annotations, the countdown UI, the header and the glow, with every time taken from the `TL` dict and `CAM_SEGS`.
- `src/compose.py`: the **voice-driven reel**. It overrides `TL` and `CAM_SEGS` with times taken from the voiceover, and adds the face video, the bubble and the text overlays.

## 0. Setup (once per session)
```bash
pip install --break-system-packages cairocffi            # numpy, opencv, Pillow, scipy usually present
bash src/get_haar_cascade.sh                              # LESSONS L20
fc-list | grep -iE "montserrat|inter"                     # fonts; otherwise set "fonts" in the config
```

## 1. Work folder
```text
work/
  in/hook.mp4  in/clip2.m4a  in/clip3.m4a  in/clip4.m4a  in/clip5.m4a
```
Run every command from `work/`. Set `export QUIZ_CONFIG=<repo>/configs/<chart>.json`.

## 2. Voice prep: `src/prep_voice.py`
- **Per piece:**
  1. trim (the hook: from `HOOK_T0` to just after its last word)
  2. `atempo=1.10` on the explanation clips only (LESSONS L11)
  3. cleanup chain: `highpass=85 → afftdn → gentle compressor`
  4. **two-pass loudnorm** to −16 LUFS
- **Pause tightening:** speech segments are found with a −38 dB energy gate. Pauses longer than `MAX_GAP` (0.40 s) are cut down at silence, with 15 ms fades.
- **Output:** `voice/<piece>.wav` and `voice/segments.json` (duration and segments, in the tightened timing).
- **Check:** read the printed segments. Count them and compare with the script's sentences (LESSONS L15).

## 3. Face track: `src/track_face.py in/hook.mp4 <HOOK_T0> <dur>`
- A Haar cascade runs at 360×640 and keeps the largest face. Misses are filled in, then smoothed over 15 frames.
- `face_track.json` holds `[cx, cy, w]` per output frame in 1080×1920 coordinates.
- The bubble crop side is 2.15 × the face width, smoothed over 45 frames, so the bubble doesn't pump.

## 3b. Person mask for the break-the-frame bubble: `src/segment_person.py`
```bash
apt-get update -qq && apt-get install -y libegl1 libgles2 && pip install --break-system-packages mediapipe
curl -sSLfo models/selfie_multiclass.tflite https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
python3 <repo>/src/segment_person.py in/hook.mp4 <HOOK_T0> <hook_need> models/selfie_multiclass.tflite   # -> person_masks.npy
```
From the moment the bubble forms until the countdown ends (LESSONS L63), the face moves up in the bubble (`face_up`) and the person is drawn again on top of the ring above the bubble's centre line (soft `feather`), so the head and hands come out of the circle.

## 4. Timeline: `compose.py timeline`
Put the per-project knobs in **`project.json`** in the work folder (example: `projects/2026-12-14-double-top/project.json`): `HOOK_T0`, `V_AUR`, `V_Q`, `T_HOOKTXT`, `T_QTEXT`, `ZOOM_Q`, `QUESTION_Y`, `HOOK_CUTS`, `END_VIEW`, `POPOUT` and `anchors` (offsets inside each clip for circles, lines, captions, pattern label, breakout, answer, comment, follow). Missing keys fall back to the 2026-12-13 rules below. The pattern label and answer come from `pattern_name` and `answer` in the chart config.

Edit the **per-project knobs** at the top of `compose.py`:

| Knob | 2026-12-13 value | How to find it |
|---|---|---|
| `HOOK_T0` | 0.45 | about 0.4 s before the first word (energy profile of the hook) |
| `V_AUR` | 1.15 | output time of the chart-reveal phrase (energy dip before "aur…") |
| `V_Q` | 2.78 | output time of "tum kya karoge" (the biggest dip near the end) |
| `CD0` | end of the hook speech + 0.05 | automatic |
| countdown | `digits=[(CD0,3),(CD0+1,2),(CD0+2,1)]` | 3 s, per the creator's preference |
| `V2…V5` | after the countdown + 0.45, then each clip + 0.15 gap | automatic |
| circles | start of clip2's 3rd segment + 0.25 / 0.85 / 1.45 | the "teen baar…" sentence |
| step-2 caption | start of clip3's 2nd segment | "price pichhle low se upar…" |
| `T_PATTERN` | 1.45 s before the end of clip4's last segment | "Isko kehte hain Ascending Triangle" |
| `T_ANSWER`, `T_COMMENT`, `T_FOLLOW` | starts of clip5's 3rd, 4th and 5th segments | each sentence of the answer clip |

**Short structure (from 2026-12-16, see docs/03):** the table above is the old long layout. With the 25–30 s structure, re-anchor these knobs before the first still:
- `T_PATTERN` → the end of **clip3** ("Isko kehte hain…").
- Breakout (`brk0`) and `T_ANSWER` → the start of **clip4** (the answer is its first sentence); the "why" caption → clip4's 2nd segment.
- Rule card → clip5's 1st segment; `T_COMMENT` and `T_FOLLOW` → clip5's 2nd and 3rd segments.
- Step-3 markings (circles, lines, boxes) happen inside clip2 and clip3 only; clip4 has no step of its own.
- Print the segments first and check the counts (LESSONS L15). Check `END` is 30 s or less before rendering.
- All of the above is built in: set `"STRUCTURE": "short"` in `project.json` (example: `projects/2026-12-16-liquidity-grab/project.json`). It skips step 2, moves 'hs' → 'liq' at clip 3 and 'liq' → 'end' at clip 4, and adds `why_text` / `rule_text` cards (`*green*`, `~red~`), `comment_text`, `STACK` (y of answer, why/rule, comment, follow, disclaimer), `LEAD_IN` and `END_TAIL`. Anchors: `liq_box`, `pattern` (clip 3), `brk`, `answer`, `why` (clip 4), `rule`, `comment`, `follow` (clip 5). **Default since 2026-12-16:** add `"ANSWER_CLIP": "clip5"` so clip 4 explains (with captions) and clip 5 carries the breakout, the answer, the rule card (`rule` = offset after the answer), comment and follow.

Camera segments:
- base → quiz at 2.75–3.25
- quiz → base at the end of the countdown
- base → hs (step 1)
- hs → sup (step 2)
- sup → liq (step 3)
- liq → **end**: a custom closing view that frames the triangle and breakout, prices 45–120, between the header and the answer stack

`timeline.json` feeds the soundtrack, so picture and sound always share the same cues.

## 4b. Full-chart opening (every reel since 2026-12-25)
`compose.py` does it by itself. Nothing waits: the countdown starts right after the hook's last word (`CD0`).

| Moment | What happens |
|---|---|
| `V_AUR` | the face shrinks into the bubble, the timeframe tag appears, the candles start building |
| before the last word | every question candle, the volume profile, the POC line and any day/week breaks are drawn (`BUILD_SPAN` is shortened by itself if the hook is short) |
| `CD0` | the countdown starts on the full chart |
| `CD0` + 0.4 | zoom to the last candles, then BUY / SELL and the question text; the timeframe, the whole profile and the POC stay visible until the countdown ends |

- The camera view `full` is fitted to the chart automatically (y 545-1110, inside the side margins).
- The zoom (`quiz_all`) stretches the **time axis only**; the price axis is fitted so the whole profile stays on screen (LESSONS L56). BUY / SELL sit between the last candle and the profile, and the countdown box goes to the emptiest spot on the left by itself.
- `V_Q`, `ZOOM_Q`, `T_QTEXT`, `BUBBLE`, `QUESTION_X` and `QUESTION_Y` in `project.json` are ignored (the bubble is 138 px at y 1340, the question at y 1046; `FULL_QUESTION_Y` moves it).
- `hook_need` in `timeline.json` is the length `in/hook.mp4` must reach (hook + about 3.4 s of B-roll).
- Hooks over about 3 s: `hook_line2` `{"text": "Jaldi batao… *BUY* ya ~SELL?~", "at": 2.97}` replaces `chart_lines` at that time. `HOOK_Y` moves the hook text (345 for the HeyGen avatar look, LESSONS L60).
- `compose.py` stops if the chart has no `"timeframe"`.
- To re-render a reel made before 2026-12-25 as it was, set `"OLD_OPENING": true` in its `project.json`. Never copy that into a new reel.

## 5. Look at stills, with the safe-zone overlay
```bash
SAFE_OVERLAY=1 python3 compose.py stills 0.6 1.45 2.4 3.1 5.0 9.6 12.0 15.6 20.0 26.0 30.6 33.8 36.0 39.6
```
- Make a contact sheet (270×480 thumbnails, 7 per row).
- Then crop full-size details: the hook text, the bubble ring and the answer stack.
- Fix everything here. **One full render per request.**

## 6. Soundtrack: `src/audio_voice.py`
- **Voice:** the hook at +2.7 dB (it was recorded quieter outdoors), then the clips at V2–V5.
- **Music:** an Am–F–C–G pad (92 bpm feel), a soft kick on the beat and offbeat hats. The bed sits at about −27 dBFS RMS. It **ducks by about 8.5 dB under the voice**, using a voice-envelope follower (30 ms attack, 350 ms release). Fade in over 0.4 s, fade out over 1.2 s.
- **SFX:**
  - a whoosh at the bubble transition and at every camera move
  - soft ticks while the candles build, then a riser and an impact on the zoom to the question
  - two-tone ticks per countdown second, and a blip at the end of the countdown
  - blips for the circles and the box
  - a blip on the pattern label
  - an impact and rising blips on the breakout
  - a two-note chime on "SAHI JAWAB"
  - soft pops for the comment and follow overlays

  SFX dip slightly under speech.
- **Master:** two-pass loudnorm to **−14 LUFS**, −1.5 dBTP, stereo 48 kHz.

## 7. Render and mux
```bash
python3 compose.py video silent.mp4            # libx264 crf 18 veryfast, yuv420p, faststart; ~1 min for 41 s
ffmpeg -i silent.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Final.mp4
```
- Write to a `.part.mp4` file and rename it only when ffmpeg exits 0.
- **Verify:** `ffprobe` (1080×1920, h264 + aac, duration), `ebur128` (about −14 LUFS), and 6 frames pulled from the *encoded* file.

## How the pieces work (for edits)
- **World and camera:** candles live in world units. `camera(t)` eases (cubic in-out) between named views, interpolating centre and log-scale. `_cam_putting(world, screen, s)` builds a view that places a point exactly where you want it.
- **Glow:** the scene is drawn a second time at ¼ resolution, blurred with σ 1.6 and σ 6, upscaled, and added on top.
- **Text:** Pillow renders once at 2–3× resolution, and cairo paints it scaled. Typing is a soft-edged gradient mask moving left to right (`Txt.draw(reveal=)`). `typed()` splits one progress value across lines by character count.
- **Overlays:** `sprite()` builds stroked, glowing or pill-shaped text once. `pop()` gives a scale pop with overshoot.
- **The bubble:**
  - the full-frame video maps to a circle around the tracked face
  - the scale interpolates from 1 to 2R/S in log space
  - the centre moves from the face to the bubble centre
  - the mask is a rounded rectangle whose half-sizes shrink to R while the corner radius grows to R
  - a white ring and soft glow are added on top

  The exit (after the countdown) scales the bubble to 0.
- **The HookVideo reader** streams frames sequentially from an ffmpeg pipe. It never holds the whole clip in memory.
