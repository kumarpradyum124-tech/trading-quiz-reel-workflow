# Trading Quiz Reel Workflow

How @tradewith_pradyum's Instagram trading-quiz reels are made with Claude:
- from **competitor research**
- through **script and recording**
- to a finished **1080×1920 reel** with a face-cam hook, animated candlestick chart, 3-second countdown, voiceover explanation, soft music and SFX

It also keeps a **lessons file**, so Claude doesn't repeat past mistakes.

```text
Research → Concept & chart → Script → Ask inputs + recording brief → Build (voice → face → timeline → stills → audio → render) → QA → Deliver → Log lessons
```

## Start here
| If you are… | Read |
|---|---|
| Claude, starting a new reel | `CLAUDE.md`, then **`LESSONS.md`** (all of it), then `docs/` in order |
| Setting up the Claude Project | `PROJECT_INSTRUCTIONS.md` (paste it into the project's instructions) |
| Looking for the code | `src/README.md` |

## Contents
- **CLAUDE.md:** operating rules, the creator's settled preferences, and the workflow table.
- **LESSONS.md:** 23 lessons (what happened → cost → rule) from the first two reels.
- **docs/**
  - 01 competitor research: the frame-by-frame breakdown method, plus the reference reel's timeline
  - 02 concept and chart design: patterns, price scale, annotations, preview
  - 03 script: structure, writing rules, and the script actually used
  - 04 inputs and recording brief: one-round questions, shoot and voice guide
  - 05 building and editing the reel: pipeline, per-project knobs, how the pieces work
  - 06 Instagram safe zone: numbers, positions that passed, the overlay check
  - 07 QA checklist
  - 08 delivery and revisions: how to deliver, how to handle feedback, the revision log
- **templates/:** inputs questionnaire, script, recording-brief message, reel breakdown sheet, lessons entry
- **src/:** `render.py` (chart engine), `compose.py` (voice-driven reel), `prep_voice.py`, `track_face.py`, `audio_voice.py`, `audio.py`, `make_reel.sh`, `get_haar_cascade.sh`
- **configs/:** chart configs: ascending triangle (BUY), head and shoulders (BUY), double top (SELL)
- **projects/:** one folder per reel, with brief, inputs, timeline, feedback and lessons

## Quick start (no voice): a 22.8 s template reel
```bash
pip install --break-system-packages cairocffi
bash src/make_reel.sh configs/example_double_top.json Double_Top_Quiz.mp4
```

## Voice-driven reel
See `src/README.md` → "Full voice-driven run". The creator's raw recordings aren't stored in this repo.
