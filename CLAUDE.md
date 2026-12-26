# CLAUDE.md: rules for making trading-quiz reels for @tradewith_pradyum

Read this file first. Then read **LESSONS.md** in full **before doing any work**. The lessons are mistakes that already happened once; repeating one is the failure this repo exists to prevent.

## Who this is for
- **Creator:** Pradyum, Instagram **@tradewith_pradyum**. Timezone: Asia/Kolkata.
- **Format:** vertical 9:16 Instagram Reels, 1080×1920, 30 fps.
- **Language:** on-screen text in **Hinglish (Roman script)**, for example "Tum kya karoge?". The creator speaks Hinglish.
- **Preferences already given (don't ask again):**
  - The hook is on camera. The face then shrinks into a framed bubble when the chart appears.
  - The countdown is **3 seconds**.
  - **Full chart before the countdown, with no wait** (2026-12-25): the whole question chart, its **timeframe** and a **volume profile** (bars + POC) build **while the hook is spoken**, and the countdown starts right after the last word. The zoom happens inside the countdown, and **all of it stays visible until the countdown ends**. Every reel, whatever the pattern: `"timeframe"` in the chart config is required, the rest is automatic (docs/05 §4b, LESSONS L55-L57). Never add a pause before the countdown, and never show the answer candles in this view.
  - The face frame is a **circle** (`BUBBLE_CORNER` 1.0 in `project.json`). (The square of 2026-12-14 was replaced on 2026-12-15.)
  - The creator **breaks the frame with the head only, from the moment the circle forms** (while still speaking the hook, 2026-12-26) until the countdown ends. The circle must never cut the head: hands stay inside the circle (`HEAD_ONLY=1 src/segment_person.py`, `POPOUT` in `project.json`).
  - **Bold voiceover captions** run under the chart during the explanation (`captions` in `project.json`), with key words in green or red.
  - **All explanation audio (clips 2-5) is generated with the ElevenLabs clone "Pradum 1" without asking** (2026-12-18; LESSONS L30). Don't ask the creator to record voice clips or which voice to use.
  - **Hooks and B-roll come from the library** (2026-12-18): `/mnt/project-files/library/` (`catalog.json`). Pick with `src/library.py pick` (docs/04 §0), log the use with `library.py used` when the reel ships, and add any new hook or B-roll the creator sends with `add-hook` / `add-broll`. Ask for a new recording only when no available hook fits.
  - After the countdown, the explanation is **voice only**, with **sound effects** under it and **no background music** (`MUSIC=0 src/audio_voice.py`).
  - The follow CTA is spoken as "…aur trading patterns aur concepts ke liye follow kar lo", not "aise chart quizzes ke liye follow karo".
  - **Reel length 25–30 s**, using the short structure in docs/03-script.md: hook → chart + countdown → one key signal → answer + why → one rule + comment prompt. Reveal the answer by about 15–21 s; never spend 20+ s explaining before the answer. Treat the creator's reference structure as a guide for timing, not as wording to copy.
  - **Clear, complete sentences come first** (2026-12-16): never cut words to hit 30 s. A reel of about 35–42 s is fine (LESSONS L36).
  - **Explain everything on the chart first, then give the answer** (2026-12-16): setup → what happened → why + rule → "Isliye sahi jawab hai …" → CTA. This overrides "reveal the answer by 15–21 s" (`ANSWER_CLIP: clip5`, LESSONS L37).
  - The creator may send **several takes in one hook file plus a silent B-roll** (2026-12-17): pick the useful take yourself (transcribe it, LESSONS L38) and play the B-roll in the countdown bubble (L39); don't ask for the hook words.
  - Keep the **explanation pace brisk**: voice at 1.10× tempo, pauses 0.4 s or shorter.
  - **Everything must sit inside the Instagram safe zone** (docs/06-instagram-safe-zone.md).
  - A small "Educational purpose only. Not financial advice." line goes at the end.
  - Never use another creator's logo, music or exact captions.

## The workflow (in order)
| Step | Doc | Output |
|---|---|---|
| 1. Competitor research | docs/01-competitor-research.md | Reel shortlist and a frame-by-frame breakdown |
| 2. Concept and chart | docs/02-chart-and-concept.md | Chart config JSON and a 5-panel preview PNG |
| 3. Script | docs/03-script.md | Hinglish script: hook, steps, answer, CTA |
| 4. Recording brief | docs/04-recording-brief.md, templates/ | Questions asked in one round, a shoot guide, a file list |
| 5. Build the reel | docs/05-build-the-reel.md | Voice prep, face track, compose, mix, render |
| 6. Safe zone | docs/06-instagram-safe-zone.md | Overlay check on stills before rendering |
| 7. QA | docs/07-qa-checklist.md | Every box ticked before delivery |
| 8. Deliver and revise | docs/08-delivery-and-revisions.md | MP4 plus a short summary; revision log updated |

## Hard rules
1. **Instagram links:** don't WebFetch them, because they are blocked. Use a browser (Claude in Chrome). If no browser is connected, ask the creator to connect one or to send the video file.
2. **Ask for inputs in one go**, using `templates/inputs-questionnaire.md`. Never ask again for something listed under "Preferences already given".
3. **Speech recognition:** Hugging Face is blocked, but ElevenLabs Scribe works through the connector (LESSONS L38). Use it for hooks. ElevenLabs voice clips come with word timings; save them. Still show the hook text in phrases, not word by word.
4. **Print the speech segments of every clip and check how many there are** before anchoring animations to them (LESSONS L15).
5. **Look at stills with the safe-zone overlay** (`SAFE_OVERLAY=1`) at every key moment before the full render.
6. One full render per request. Fix problems on stills first.
7. Deliver the MP4 with a short summary: what's in it, what I assumed, what to check. Don't recap the steps.
8. **At the end of every project:**
   - add any new mistake to LESSONS.md, using `templates/lessons-entry-template.md`
   - add a folder under `projects/` with the brief, script, config, timeline and revision log
   - update "Preferences already given" if the creator stated a new one

## Repo map
- `src/`: all code. Its README explains each script.
- `configs/`: chart configs (examples and real projects).
- `/mnt/project-files/library/`: the recorded hooks and B-roll (`catalog.json`); `src/library.py` analyses, picks and logs them.
- `templates/`: hook library (10 reusable recorded hooks), questionnaire, script template, recording-brief message, reel breakdown sheet, lessons entry.
- `projects/`: one folder per finished reel (brief, decisions, timeline, feedback).
