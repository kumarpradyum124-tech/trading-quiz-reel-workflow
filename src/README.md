# src: the code

| File | What it does | Run as |
|---|---|---|
| `render.py` | The chart engine: candles, camera, annotations (circles, lines, zone boxes, brace, arrow), countdown UI, header, glow. Every time comes from `TL` and `CAM_SEGS`; the defaults are the 22.8 s template. | `QUIZ_CONFIG=cfg.json python3 render.py stills 5.6 12.9 …` / `video out.mp4` |
| `audio.py` | Soundtrack for the 22.8 s template (no voice). | `QUIZ_CONFIG=cfg.json AUDIO_OUT=a.wav python3 audio.py` |
| `make_reel.sh` | Template reel in one command: video + audio + mux. | `bash make_reel.sh cfg.json Out.mp4` |
| `prep_voice.py` | Cleans, levels and speeds up the voice clips, tightens pauses, and writes `voice/segments.json`. | from `work/`: `python3 <repo>/src/prep_voice.py` |
| `track_face.py` | Face track for the bubble → `face_track.json`. | `python3 track_face.py in/hook.mp4 0.45 8.0` |
| `get_haar_cascade.sh` | Fetches the face-detector XML from PyPI (LESSONS L20). | `bash get_haar_cascade.sh` |
| `segment_person.py` | Person mask per hook frame for the break-the-frame bubble → `person_masks.npy`. | `python3 segment_person.py in/hook.mp4 0.0 9.0 models/selfie_multiclass.tflite` |
| `compose.py` | The voice-driven reel: timeline from the voice, face bubble, overlays, safe-zone check. `"STRUCTURE": "short"` in project.json gives the 25-30 s layout (docs/05). | `… compose.py timeline` / `stills …` / `video silent.mp4` |
| `library.py` | Hook and B-roll library: analyse a clip (cuts, takes, speech, emphasis, motion, score), add hooks/B-roll to `catalog.json`, pick the best hook + B-roll + timings for the next reel, log uses. | `python3 library.py pick` / `add-hook …` / `add-broll …` / `used …` |
| `audio_voice.py` | Voice + ducked music + SFX on the timeline's cues, mastered to −14 LUFS → `mix.wav`. | `python3 <repo>/src/audio_voice.py` |

## Full voice-driven run (from a work folder)
```bash
export REPO=/path/to/trading-quiz-reel-workflow QUIZ_CONFIG=$REPO/configs/<chart>.json
pip install --break-system-packages cairocffi && bash $REPO/src/get_haar_cascade.sh
python3 $REPO/src/prep_voice.py                      # check the printed segments!
python3 $REPO/src/track_face.py in/hook.mp4 0.45 8.0
python3 $REPO/src/compose.py timeline                # after editing the per-project knobs
SAFE_OVERLAY=1 python3 $REPO/src/compose.py stills 0.6 1.45 2.4 3.1 5 9.6 12 15.6 20 26 30.6 33.8 36 39.6
python3 $REPO/src/audio_voice.py
python3 $REPO/src/compose.py video silent.mp4
ffmpeg -i silent.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Final.mp4
```
`prep_voice.py` reads `in/hook.mp4` and `in/clip2.m4a` … `in/clip5.m4a`. Change the `PIECES` dict if the names, the hook start/end or the clip count differ.
