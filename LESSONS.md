# LESSONS.md: mistakes made once, and the rule that prevents them

Read all of this before starting a new reel. Add new entries at the bottom, using `templates/lessons-entry-template.md`.

Each entry has the same parts:
- **What happened:** the mistake or surprise.
- **Cost:** what it cost (time, a round trip with the creator, a re-render).
- **Rule:** what to do from now on.

---

## Research and access

### L1. Instagram blocks WebFetch
- **What happened:** WebFetch on the reel URL returned nothing useful.
- **Cost:** a wasted call, plus a round trip with the creator.
- **Rule:** for any instagram.com link, go straight to a browser (Claude in Chrome). Load its tools in one ToolSearch call, then call `tabs_context_mcp` first.

### L2. No browser was connected at first
- **What happened:** the built-in browser wasn't available in that chat, and Claude in Chrome reported "extension not connected". The creator had to set it up, then say "try again" twice.
- **Cost:** 2 extra round trips.
- **Rule:** check browser availability right at the start. If nothing is connected, offer both options in one message: connect Claude in Chrome, **or** download the reel and attach the MP4. Either one is enough.

### L3. Studying a reel by watching it play is unreliable
- **What happened:** screenshots of a playing video catch random moments.
- **Cost:** gaps in the breakdown.
- **Rule:**
  - pause the `<video>` element with JavaScript
  - seek to exact times (every 0.5–1 s, finer around transitions)
  - take a zoomed screenshot of the video rectangle at each time
  - move the mouse off the video first, so the cursor isn't in the frames

  The snippet is in docs/01-competitor-research.md. The first `<video>` in the list is the active reel; check its `duration` and `getBoundingClientRect()`.

### L4. Competitor branding
- **What happened:** the reference reel carried AccuTrader's logo, wordmark and music.
- **Cost:** none, because it was caught.
- **Rule:** never reproduce another brand's logo, wordmark, characters, music or exact captions. Copy the *format and motion*, then use the creator's own handle, chart, words and synthesised music.

## Asking the creator

### L5. Inputs were asked over several rounds
- **What happened:** the pattern, camera setup, background audio, text language, brand handle and script ownership were asked across 2 question cards and 3 messages. The handle was only asked after the first video was finished, so it shipped with "YOUR BRAND".
- **Cost:** extra round trips and one re-render.
- **Rule:** ask everything in **one round** with `templates/inputs-questionnaire.md`: 2 cards of up to 4 questions each, sent back-to-back. Don't ask anything listed under "Preferences already given" in CLAUDE.md.

### L6. Unanswered questions
- **What happened:** the disclaimer and the on-screen spelling were asked about, but the creator didn't answer.
- **Cost:** none.
- **Rule:** use the default (add the disclaimer; use clean Hinglish spelling), say so in one line at delivery, and offer to change it.

## Recordings

### L7. No speech recognition
- **What happened:** Hugging Face is blocked, so no Whisper or other ASR model can be downloaded.
- **Cost:** no word timings.
- **Rule:**
  - ask for **one audio file per script section** (clip2 = step 1, clip3 = step 2, …)
  - time events from silence-detected speech segments
  - show hook text as **phrases** that pop on the speech segments, not word-by-word karaoke
  - if exact word sync matters, ask the creator for the second-marks

### L8. The recorded hook didn't match the script
- **What happened:** the script's hook had 3 lines. The creator said a shorter version, about 3.7 s of speech, then gestured silently for about 12 s.
- **Cost:** none, because it was handled. The silent gesture footage filled the face bubble during the countdown.
- **Rule:** never assume the recording matches the script.
  - Measure the speech with an energy profile; dips mark the phrase boundaries.
  - Ask the creator to hold on camera for about 4 s after the last line. That footage plays inside the bubble during the countdown.

### L9. The hook and the voice clips sounded different
- **What happened:** the hook was recorded outdoors on the phone camera's mic and came in at −18.7 LUFS, with a different tone. The indoor clips were around −16 LUFS.
- **Cost:** a slightly audible mismatch.
- **Rule:** the recording brief says to use the same mic in a quiet place. In the mix, level everything to −16 LUFS (two-pass loudnorm) and add about +2.7 dB to a quiet hook. Master at −14 LUFS.

### L10. Long dead silences inside clips
- **What happened:** clip 5 had a 3.8 s silence (−60 dB) in the middle.
- **Cost:** dragging pace in v1.
- **Rule:** always run pause tightening (prep_voice.py, `MAX_GAP`). Pauses are cut at silence, so every word stays.

## Pace

### L11. The explanation felt slow (v1 feedback)
- **What happened:** at natural speed, with 0.55 s pauses and 0.25 s gaps between clips, the creator said the explanation was "very slow".
- **Cost:** a full revision (v2).
- **Rule:** the defaults are now:
  - `TEMPO = 1.10` (atempo keeps the pitch)
  - `MAX_GAP = 0.40` s
  - 0.15 s between clips
  - 0.45 s from the end of the countdown to the first explanation line

  The hook stays at 1.0× because it is lip-synced video. v2 ran 41 s instead of 45 s.

## Layout

### L12. v1 ignored the Instagram safe zone
- **What happened:** v1 put the handle in the top 220 px, and the face bubble, answer badge, comment prompt, follow pill and disclaimer in the bottom 420 px, where Instagram's UI covers them.
- **Cost:** a full revision (v2).
- **Rule:** design inside the safe zone from the start:
  - top 220 px clear
  - bottom 420 px clear
  - 35 px clear at each side
  - the right-hand like/comment/share column (x > 950, y > 1150) clear

  Check stills with `SAFE_OVERLAY=1` before rendering. Positions that work are in docs/06.

### L13. The zone boxes were too opaque
- **What happened:** the support and liquidity boxes rendered nearly solid white, which hid the candles.
- **Cost:** a re-render of stills.
- **Rule:** use a light grey fill (0.80) at alpha 0.50, and keep the boxes' glow contribution low (0.07).

### L14. Glow tinted small red candles orange
- **What happened:** wide bloom from neighbouring green candles washed over small red bodies.
- **Cost:** a re-render.
- **Rule:** glow weights 0.7 (tight, σ 1.6) and 1.0 (wide, σ 6) at quarter resolution, not 0.85 and 1.25.

### L15. Segment counts change when tempo or pause settings change
- **What happened:** after the 1.10× tempo change, two segments of clip 4 merged (3 became 2). `s4[2][0]` then raised an IndexError.
- **Cost:** a crash, then a fix.
- **Rule:**
  - print every clip's segments after `prep_voice.py`
  - anchor events by meaning, not by a blind index (for example "1.45 s before the end of the last segment")
  - add a fallback whenever an anchor uses an index

### L16. Text collided with other elements during transitions
- **What happened:**
  - the question text in the caption slot would have overlapped the countdown box
  - at y 1062 it would have sat on early candles in the wide view, before the zoom
- **Cost:** re-planning.
- **Rule:**
  - put the question text between the chart and the bubble (y about 1062)
  - pop it only after the zoom has started
  - shorten the chart build so the zoom starts early (build span 1.45 s)
  - check stills *during* transitions, not only at the holds

### L17. A caption ran off the edge
- **What happened:** the step-3 caption "Resistance ke neeche squeeze ho raha hai" in 2 lines ran past the right edge at 1.6× zoom.
- **Cost:** a re-render of stills.
- **Rule:** captions to the right of a zone get **14 characters or fewer per line** (3 short lines). Captions elsewhere get 22 characters or fewer.

### L18. Bearish setups break the default layout
- **What happened:** on a double-top test, the zone-2 caption sat on the breakdown candles and the timer box sat over candles.
- **Cost:** none, because it was caught in testing.
- **Rule:**
  - use `zone2_side` to pick the side with empty space
  - use `timer_backing` 0.8 whenever candles sit behind the countdown box

## Environment

### L19. cairocffi and numpy buffers
- **What happened:** `create_for_data(memoryview(arr))` failed because the length counts rows, not bytes.
- **Cost:** a crash.
- **Rule:** use `memoryview(arr).cast('B')`.

### L20. Haar cascade files were missing from the installed OpenCV
- **What happened:** `cv2.data.haarcascades` didn't exist.
- **Cost:** a crash.
- **Rule:** run `src/get_haar_cascade.sh`. It pulls the opencv-python-headless wheel from PyPI (allowed) and extracts the XML.

### L21. Network allowlist
- **What happened:** only package registries (PyPI, npm) and GitHub are reachable from the shell.
- **Cost:** model downloads fail.
- **Rule:** don't plan on Hugging Face models or other downloads. Synthesise the music with numpy, and take fonts from the system.

## Process

### L22. A reusable workflow wasn't saved as a skill until the creator asked
- **What happened:** the creator had to ask "have you added it to your skills?"
- **Cost:** a round trip.
- **Rule:** at the end of any new, repeatable workflow, offer once to save or update it as a skill or in this repo.

### L23. GitHub wasn't linked
- **What happened:** `gh` had an invalid token, and no GitHub account was linked in claude.ai.
- **Cost:** the creator had to link GitHub.
- **Rule:** Claude can't create repos from here, and Claude in Chrome is unreachable when the creator is on mobile. The route that worked:
  1. The creator creates an **empty** repo at github.com/new and sends the link.
  2. Run `add_repo(owner, repo, access="push")`.
  3. Clone with `--depth 1` (an empty clone is fine).
  4. `git pull <local repo> main`.
  5. `git push -u origin main`.

  Ask for the repo link in the **same message** as delivering the zip. Don't do it as a separate step.

## 2026-12-14 (double top reel)

### L24. Montserrat isn't installed in a fresh container
- **What happened:** `render.py` stopped with "font not found: Montserrat[wght].ttf". raw.githubusercontent.com returned 403.
- **Cost:** a few minutes.
- **Rule:** get it from npm: `npm pack @fontsource-variable/montserrat@5`, then convert `montserrat-latin-wght-normal.woff2` to TTF with fontTools (`pip install fonttools brotli`, `f.flavor=None; f.save(...)`) into the path the config expects.

### L25. "Break the frame" needs a person mask, and MediaPipe needs libEGL
- **What happened:** the creator asked to pop out of the bubble during the countdown. The MediaPipe wheel (PyPI) has no models and failed with `libEGL.so.1` missing. The first masks came out grey because `2 * uint8_array` overflowed.
- **Cost:** two re-runs of the segmentation.
- **Rule:**
  - `apt-get install -y libegl1 libgles2`, `pip install mediapipe`
  - download `selfie_multiclass_256x256.tflite` from storage.googleapis.com/mediapipe-models (reachable)
  - run `src/segment_person.py`; cast to float **before** any arithmetic on uint8 masks
  - threshold the soft mask (90..200 to 0..255) or a faint haze shows as a dark box around the bubble

### L26. The hook video had a jump cut
- **What happened:** the hook had a cut at 4.13 s (the creator steps back). Smoothing the face track across it would drift the bubble crop for about 1.5 s.
- **Cost:** none, because the frame-difference check caught it.
- **Rule:** before tracking, find cuts with a frame-difference scan (mean abs diff of 90x160 grey frames, spikes about 3x the rest). Pass them as `CUTS=` to `track_face.py` and `HOOK_CUTS` in `project.json`, so each shot is smoothed on its own.

### L27. An early question line pushes the zoom earlier
- **What happened:** "tum kya karoge" landed at 2.5 s, but the zoom was hard-coded at 2.75 s. The question text then popped over the candles in the wide view (L16 again).
- **Cost:** a re-check of stills.
- **Rule:** the zoom now follows `V_Q` (`ZOOM_Q`), and the question pops at `T_QTEXT`. Set `T_QTEXT` so the text appears after the zoom is about 70% done.

### L28. The first break-the-frame popped the shirt out too
- **What happened:** v1 drew the whole person mask outside the circle above its centre line. The shoulders stuck out as faded red wings, forearms faded out at the cut line, the head faded in as a half-transparent ghost, and the head nearly touched the question text. The creator rejected it.
- **Cost:** a full revision (v2).
- **Rule:**
  - pop out **hair + skin + accessories only** (`popout_masks.npy`), never clothes, so the shirt stays inside the circle
  - set the cut line near the bubble's bottom (`cut` 0.9), so arms don't fade out mid-forearm
  - switch the pop-out to full opacity at once, and let the head rise out as the face slides up
  - keep at least 50 px between the hair and the question text (bubble y 1320, `face_up` 0.40, question y 975)
  - check a strip of bubble crops every 0.3 s through the countdown, not one still

### L29. The explanation felt boring without captions, and the circle frame didn't land
- **What happened:** after v2 the creator asked for a square face frame instead of the circle, and for on-screen captions because the reel "is looking boring".
- **Cost:** a third version (v3).
- **Rule:**
  - voiceover captions are now standard: `captions` in `project.json`, one text per speech segment, `*green*` / `~red~` key words, y 1290, 64 px, until "SAHI JAWAB"
  - the words come from the script (no ASR), so say so at delivery and ask the creator to flag any line they said differently
  - chunk captions in balanced pieces; greedy chunking left one-word chunks like "hua." and cost a second render
  - the face frame is a rounded square (`BUBBLE_CORNER` 0.16), not a circle

## 2026-12-15 (FVG reel)

### L30. The ElevenLabs connector can't clone a voice
- **What happened:** the creator asked for an ElevenLabs clone of their voice. The connector only designs voices from a text description and generates speech; there is no instant-voice-clone tool, and api.elevenlabs.io isn't reachable from the shell.
- **Cost:** one round trip.
- **Rule:**
  - make the clone sample yourself: concatenate the creator's earlier clean recordings (hook audio + clips), `highpass, afftdn, silenceremove, loudnorm -16`, mono MP3, 30-60 s
  - in the same message, ask the creator to create it at elevenlabs.io (Voices, Add a new voice, Instant Voice Clone) and send its name
  - find it with `creative_list_voices(search=<name>)`; the clone now exists: **"Pradum 1"** (voice_id 929P6enWKTKFlBSKutsv)
  - generate one clip per script section on one flow (`creative_create_flow` first); download from `fallback_download_url` (storage.googleapis.com is allowed, elevenlabsusercontent.com may not be)
  - write the handle as words ("trade with Pradyum"), so the TTS doesn't read "@" or underscores
  - the result carries **word timings**: save them; they make anchors exact (divide by 1.10 for the tempo, then shift to the tightened segment start)

### L31. OpenCV 5 has no CascadeClassifier
- **What happened:** `pip install mediapipe` pulled opencv-contrib-python 5.x, and `track_face.py` failed with "module 'cv2' has no attribute 'CascadeClassifier'".
- **Cost:** a re-install.
- **Rule:** `pip install "opencv-python-headless<5" "opencv-contrib-python<5"` after installing mediapipe. scipy is also missing in a fresh container (`prep_voice.py`).

### L32. A chart with a zone-1 box got the template's box timing
- **What happened:** `compose.py` never set `sup_box`/`brace`, so the step-2 box would have appeared at the 22.8 s template's 14.5 s. The double top had no zone-1 box, so it went unnoticed.
- **Cost:** none, caught while reading the code.
- **Rule:** `compose.py` now times the box from clip 3 (`anchors.sup_box`, default 0.35 s). When a chart uses a feature the last reel didn't, check its timing in `compose.py` before the stills.

### L33. The default step-1 framing put the rally under the caption
- **What happened:** for the FVG, the circles sit low and the rally climbs up and to the right, straight through "Badi candle ne / gap chhod diya".
- **Cost:** one re-render of the preview.
- **Rule:** set `cams` in the chart config (`{"hs": [x, y, scale], "sup": [...], "liq": [...]}`) to place each step's focus point where the chart has room, and check the step-1 panel of the preview first.

### L34. v1 feedback: no music, circle frame, head-only pop-out, new follow line
- **What happened:** after FVG v1 the creator asked to (1) remove the background music, (2) replace "aise chart quizzes ke liye follow karo" with "trading patterns aur concepts ke liye follow kar lo", (3) go back to a circle during the countdown and let only the head come out, not the hands.
- **Cost:** a second version (v2) and one more ElevenLabs generation for clip 5.
- **Rule:**
  - these are now the defaults in CLAUDE.md: `MUSIC=0` for `audio_voice.py`, `BUBBLE_CORNER` 1.0, `HEAD_ONLY=1` for `segment_person.py` (hair + face skin only)
  - a changed CTA sentence changes clip 5's segment count (6 became 7 here): re-anchor `answer`, `comment`, `follow` and the clip-5 captions by meaning (L15)

## 2026-12-16 (Liquidity grab, first short-structure reel)

### L35. The ElevenLabs clone speaks slower than the word-count estimate
- **What happened:** the first script (66 words, ~2.5 words/s planned) came back from "Pradum 1" at 31 s of raw speech; with the hook and countdown the reel would have run about 36 s, over the 30 s limit. The clips were regenerated with a shorter script (about 50 words). Separately, `compose.py` crashed with an IndexError because the default circle anchor (`s2[2]`) was evaluated even though `anchors.circles` was set (L15 again).
- **Cost:** a second round of ElevenLabs generations (about 300 credits) and one crash.
- **Rule:**
  - for the clone, budget about **2 words per second of raw speech** and add up `duration_secs` before building, so the length is known early (but see L36: never cut words to hit a length)
  - add up the `duration_secs` of the generations *before* downloading; END = CD_END + 0.45 + sum(raw)/1.1 + gaps + tail must be 30 s or less
  - every default anchor in `compose.py` is now guarded against short segment lists; keep new ones guarded

### L36. v1 feedback: "not explaining clearly, skipping words"
- **What happened:** to fit the 30 s cap, the script was cut to telegraphic Hinglish ("Sahi jawab SELL", "stops hit hue, close neeche", "Rule: wick upar, close neeche"). The creator said the explanation wasn't clear and words were skipped. An energy check showed the edit had cut no audio; the missing words were in the script.
- **Cost:** a second version (v2) and another round of ElevenLabs generations.
- **Rule:**
  - write every line as a **complete, natural sentence** (subject, verb, "hai/hua", connectors like "aur", "kyunki", "lekin"). Never drop words to save time
  - clarity beats the length target: the creator accepted about 38 s. Keep the answer by about 21 s by keeping clips 2-3 to one idea each, not by clipping words
  - if a script can't fit, say so with the real length before generating, and let the creator choose

### L37. v2 feedback: the answer came before the explanation
- **What happened:** following the short structure ("answer + why" in one clip), v2 revealed SAHI JAWAB right after naming the pattern and explained why only afterwards. The creator said the answer came too quickly: everything should be explained on the chart first, and the answer given last.
- **Cost:** a third version (v3) and two more ElevenLabs generations.
- **Rule:**
  - order is **setup → what happened → why it matters (+ rule) → "Isliye sahi jawab hai …" → CTA**. The answer is the conclusion, never followed by its reason
  - build with `"STRUCTURE": "short"` plus `"ANSWER_CLIP": "clip5"`; voiceover captions run through clip 4
  - the answer lands at about 33-35 s with a full explanation; that is fine (it overrides the "answer by 21 s" guide)

## 2026-12-17 (Liquidity sweep)

### L38. The hook file held three takes of the same line
- **What happened:** the uploaded hook ran 7.1 s of speech with cuts at 2.30 and 4.83 s. Without words it looked like one long hook, so the first plan ran 48 s with the countdown starting at 7.3 s. Transcription showed the same line ("Trader ho, is chart par buy karoge ya sell?") said three times.
- **Cost:** one round trip with the creator and a re-prep of the hook, face track and masks.
- **Rule:**
  - when a hook has jump cuts and repeated energy patterns, suspect multiple takes; get the words before planning the timeline
  - transcribe with ElevenLabs Scribe: extract the audio as MP3, `creative_create_asset_upload`, PUT to the upload_url, `creative_finalize_asset_upload` with a flow_id, `creative_transcribe_audio`. This needs `elevenlabsusercontent.com` in the environment allowlist (added 2026-12-17), which also makes the generation download links work. This replaces L7's "no ASR" for the hook
  - keep one take (the last one if they look equal, since it runs straight into the hold) and log which in the project README

### L39. A separate B-roll for the countdown bubble
- **What happened:** the creator sent a silent B-roll (hands together, a calm look) next to the hook.
- **Cost:** none.
- **Rule:** join it after the chosen hook take into `in/hook.mp4` (both scaled to 1080x1920 at 30 fps, silent audio on the B-roll), add the join to `HOOK_CUTS` and `CUTS=`, then track and segment the joined file. Hook texts are now knobs: `hook_text`, `chart_lines`, `question_text` in project.json.

## 2026-12-18 (library)

### L40. Hooks were only in one chat's uploads
- **What happened:** the creator asked for a library of the hooks sent so far. The 2026-12-13 red-shirt hook (`hook.mov`), used in four reels, was never copied to the project's shared folder, so no later chat could reach the file.
- **Cost:** the creator has to upload it again.
- **Rule:** every hook or B-roll the creator sends goes into `/mnt/project-files/library/` with `library.py add-hook` / `add-broll` on the day it arrives, before the reel is built.

### L41. Library hooks broke two compose assumptions
- **What happened:** testing library hooks on stills: (1) long hook texts at 76 px ("Ek candle ne game palat diya", 960 px) ran into the like/comment column at y 1140; (2) with the chart reveal set from the spoken question word, `V_Q` came before the chart lines finished typing, so "Kaunsi candle?" showed for only 0.2 s.
- **Cost:** a re-check of stills; no render.
- **Rule:**
  - keep `hook_text` at 850 px or less at 76 px Montserrat 800 (about 18 characters); measure it with PIL before using a new line
  - `library.py pick` now sets `V_Q` = `ZOOM_Q` (the zoom at the end of the hook), and `compose.py` finishes typing `chart_lines` 0.35 s before `V_Q`
  - the chart reveal goes on the hook's second phrase and never later than about 1.2 s

## 2026-12-18 (IFVG)

### L42. The picker's timings flashed the chart line on a short hook
- **What happened:** for H010 (1.9 s of speech), `library.py pick` set `V_Q` = `ZOOM_Q` = 1.5 with `V_AUR` 1.2. `compose.py` types `chart_lines` between `V_AUR`+0.2 and `V_Q`−0.35, so "Dhundh paoge?" would have shown for about 0.1 s, and the camera zoomed onto the last candle before it was built (an empty frame at 1.9 s).
- **Cost:** two extra rounds of stills; no render.
- **Rule:**
  - `library.py pick` now keeps `V_Q` ≥ `V_AUR` + 0.75, `ZOOM_Q` ≥ `V_AUR` + 0.6 and `T_QTEXT` ≥ `V_Q` + 0.1
  - for any hook under about 2.5 s, check stills every 0.2 s from `V_AUR` to the countdown: the chart line must be readable and the zoom must land on built candles
  - library hooks are already loudness-matched by `prep_voice.py`: run `audio_voice.py` with `HOOK_GAIN_DB=0`

## 2026-12-18 (Inducement)

### L43. A wide zone box pushed its caption off screen
- **What happened:** the demand zone runs from the rally's origin (candle 6) to the tap (candle 52). The default `liq` camera centres the box at 1.6×, so the zone-2 caption (drawn past the box's right end) landed off the frame; at a manual 1.0× in compose it crossed the 35 px side margin.
- **Cost:** two rounds of stills; no render.
- **Rule:** when `zone2` spans more than about 20 candles, set `cams.liq` by hand (about [420, 930, 1.05] for a box from candle 5 to 52) and keep `zone2_caption` lines to 11 characters or fewer; check the caption against the yellow line at full size.

### L44. Two-sentence explanation clips plus a long rule ran the reel to 45 s
- **What happened:** clip 4 had the trap explanation and a two-part rule (40 words, 15.4 s raw). The reel came out at 45.5 s, above the 35-42 s the creator has accepted.
- **Cost:** none yet; flagged at delivery.
- **Rule:** before generating, count words: clips 2-4 together at about 75 words or fewer (Pradum 1 speaks about 2.6 words/s before the 1.1× tempo) keeps the reel near 42 s. Keep the rule to one clause; put a longer rule on the rule card instead of in the voice.

## 2026-12-21 (BPR)

### L45. libegl1 wasn't found until apt-get update ran
- **What happened:** in a fresh container `apt-get install -y libegl1 libgles2` failed with "Unable to locate package", so `segment_person.py` stopped with `libEGL.so.1` missing.
- **Cost:** one failed segmentation run.
- **Rule:** run `apt-get update -qq` before the install in L25, and check `ldconfig -p | grep libEGL` before segmenting.

### L46. A two-gap pattern needed coloured bands, not grey boxes
- **What happened:** BPR is defined by a bullish and a bearish FVG overlapping. The engine only had dashed lines and grey zone boxes, so the two gaps and their overlap couldn't be told apart.
- **Cost:** none; added before the stills.
- **Rule:** use `fvg_bands` in the chart config (green/red, behind the candles) for any FVG-based chart, time each band on its "gap" word with `anchors.fvg`, and keep the grey zone-2 box for the single zone the answer depends on (here the overlap).

## 2026-12-22 (Breaker block)

### L47. ElevenLabs generations stuck at "pending" through the connector
- **What happened:** four v4 clips stayed pending for two hours. A second run on v4 and one on v3 also hung, and later calls failed with "Query rejected by admin query settings". The website still worked, and the creator generated all four lines there as one MP3.
- **Cost:** about two hours and several messages.
- **Rule:**
  - a clip normally takes seconds. After about 5 minutes pending, send the creator **all four lines as one block to paste** on elevenlabs.io (Pradum 1, v4, one file) straight away, instead of waiting and retrying
  - check `account_get_usage` before and after: pending clips had not been charged
  - split the single file at the longest pauses that match the script's sentences (`prep_voice.py` reads any format named clipN.m4a). It has no word timings, so anchor by the pauses and by position in the sentence

### L48. The question text sat on the rising candles
- **What happened:** with a steep rally into the last candle, "Tum kya karoge?" (centred, y 975) covered the candles on the left.
- **Cost:** one round of stills; no render.
- **Rule:** set `QUESTION_X` in project.json (680 here) to move the question into the empty side, keeping its right end inside x 1045.

### L49. A zone that changes role should change colour
- **What happened:** the engine could only draw a zone in one colour, but a breaker is about resistance becoming support.
- **Cost:** none; added before the stills.
- **Rule:** use `"flip": true` on the `fvg_bands` entry, time it on the word with `anchors.fvg_flip`, and set `zone2_fill: false` so the grey box doesn't cover the colour.

## 2026-12-23 (Order block variations)

### L50. Three concepts in one reel needed one camera and one name per clip
- **What happened:** the short structure has one step-1 view, one zone view and one pattern name. A reel on three blocks needed a view, a zone and a name in each of clips 2-4, or every zone would have appeared at once.
- **Cost:** none; added before the stills.
- **Rule:** when a request lists several related concepts, build **one chart where they form one after another** and give each its own clip. Use `views`, `pattern_labels` and `["clip3", 1.2]` anchors in project.json, and `label` on each `fvg_bands` entry (example: `projects/2026-12-23-order-block-variations/`). Keep to three concepts: this one ran 41.6 s, the top of the accepted range.

### L51. A long question line leaves no empty side to move into
- **What happened:** "Aur tum? BUY ya SELL?" is about 860 px wide at 70 px, so `QUESTION_X` (L48) couldn't move it off the candle lows, and lowering it brought it too close to the hair.
- **Cost:** one round of stills; no render.
- **Rule:** with hook H003, keep the quiz-view lows above y 950: no candle low in the last 25 or so question candles more than about 16 price units below the last close.

## 2026-12-24 (Volume imbalance and opening gaps)

### L52. A 60 px caption line of 24+ characters runs into the like/comment column
- **What happened:** "aur agle din ke open ka gap" and "New Week Opening Gap hai." reached x 1000 at y 1290, inside the icon column. The automatic chunking also left one-word captions ("hai.", "hain.") again (L29).
- **Cost:** two rounds of stills; no render.
- **Rule:** use caption size 52 when a term can't be split, and keep each line at 820 px or less (x 130-950). Break the captions by hand with `|` in the text ("Isko *Volume Imbalance*|kehte hain.").

### L53. Finished zones crowded the later views
- **What happened:** with three named zones plus a volume profile, the first zones stayed on screen, sat behind the caption, and were covered by SAHI JAWAB in the end view.
- **Cost:** one round of stills; no render.
- **Rule:** fade a finished zone and its circle with `anchors.fvg_out` / `anchors.circ_out`, and use `off` on a name pill when the voice moves to the next concept inside the same clip.

### L54. A volume profile must come from the candles
- **What happened:** the profile's low-volume area and POC carry the answer, so hand-drawn bars could contradict the chart.
- **Cost:** none; built that way from the start.
- **Rule:** use `volume_profile` (computed from the candles), print `render.VP_POC` and `VP_BINS`, and shape the closes until the POC sits where price holds. Four concepts ran 44.4 s: for the next one, stay at three (L50).

## 2026-12-25 (full chart before the countdown)

### L55. Viewers had to decide without seeing the whole chart
- **What happened:** the complete chart was on screen for well under a second before the zoom, with no timeframe and no volume profile. The creator asked: "From the next reel add time frame volume profile and show full chart before the countdown starts so the viewers will know everything before making a decision".
- **Cost:** none for finished reels; applies from the next reel.
- **Rule:**
  - the full-chart opening (docs/05 §4b) is on by default; set `"timeframe"` in every new chart config
  - the profile is computed from the question candles only: never include answer candles
  - the timing is in L57: the first version held the chart for 3 s and was rejected

### L56. The zoom hid the volume profile again
- **What happened:** in the first preview of the new opening, the volume profile faded when the chart zoomed for the countdown and only the POC line stayed. The creator said: "No when you zoom there should be all visible : time frame volume profile".
- **Cost:** a second preview.
- **Rule:**
  - what viewers need for the decision stays on screen until the countdown ends, not only before it
  - zoom the time axis, not the price axis: a uniform 1.6x zoom pushes most of the profile off screen
  - when a new element is added to one view, check it in every view up to the end of the countdown before showing a preview

### L57. A 3 s hold before the countdown felt like waiting
- **What happened:** to show the full chart, the second preview held it silently for 3 s after the hook. The creator said: "Dont wait before the count down".
- **Cost:** a third preview.
- **Rule:** new information goes on screen **while the hook is spoken**, never in an added pause. The countdown starts within about 0.1 s of the last word (`CD0`), and the camera zooms inside the countdown.

## 2026-12-25 (Engulfing candle at the POC)

### L58. The default circle took in the neighbouring candles
- **What happened:** the pattern is two adjacent candles, but a circle big enough for the tall green one also covered three earlier candles, so it was unclear which candle engulfs which.
- **Cost:** one round of stills; no render.
- **Rule:** for one or two candles, give the `circles` entry its own size: `[i, p, r]` for a small candle, `[i, p, rx, ry]` (ellipse) for a tall one, with a tight clip view (scale about 2.4). Mark the covered body with an `fvg_bands` band.

### L59. A tight view pushed the volume profile through the header
- **What happened:** at 2.4x the profile bars ran up behind TRADING QUIZ and out of the safe zone, and the POC label was cut at the right edge.
- **Cost:** one round of stills; no render.
- **Rule:** the bars now fade out above y 530 by themselves. For the label, place the view so that the profile's `right` candle lands at x 880 or less at 2.4x (x 930 or less near 1x).

## 2026-12-26 (Break and retest, first avatar hook)

(L24-L29 of the avatar-hook project are in PR 15 under the same numbers as other lessons here; renumber them when both are merged.)

### L60. A close-up avatar left empty edges in the face bubble
- **What happened:** the HeyGen look is framed much closer than the phone hooks. The bubble crop (2.15 x the face width) came out wider than the video, so the circle showed black strips at the sides and bottom, and the shrinking frame opened wider than the picture.
- **Cost:** two rounds of stills; no render.
- **Rule:** `compose.py` now keeps the crop and the shrinking window inside the video. For this look set `HOOK_Y` 345 (text on the wall above the head, not on the mouth) and `POPOUT.face_up` 0.24 (keeps about 50 px between the hair and the question).

### L61. An avatar hook needs its own silent hold and its clean render
- **What happened:** the delivered hook had text burned in, which would have shrunk into the bubble with the face, and it ended 0.3 s after the last word, so there was nothing for the countdown.
- **Cost:** 1 short HeyGen clip; no round trip.
- **Rule:**
  - take the clean render from HeyGen (`lookup_videos`) and check that it is the same picture; draw the text in `compose.py` (`hook_text`, `chart_lines`, `hook_line2` for a second line in hooks over about 3 s)
  - for the countdown, reuse library B005; for a new look, make a clip lip-synced to 4.6 s of silence with the motion prompt "Silent, lips closed the whole time, waiting for an answer"

### L62. Montserrat (latin) has no arrow glyph
- **What happened:** "RESISTANCE → SUPPORT" showed an empty box instead of the arrow.
- **Cost:** one round of stills; no render.
- **Rule:** use words in name pills ("RESISTANCE BANA SUPPORT"), and read every new label on a still.

### L63. The circle cut the head in half while the hook was still being spoken
- **What happened:** the head only broke out of the circle at the countdown. Since the full-chart opening (L55-L57) the creator talks inside the circle for 1.5-3 s before that, and the ring cropped the hair and forehead. The creator said: "my face is half seen".
- **Cost:** a second version (v2).
- **Rule:** `compose.py` now lifts the head out as the circle forms (`V_AUR` + 0.15 to + 0.6), and `POPOUT.lead` is ignored. Check bubble crops every 0.1 s while the circle forms and every 0.4 s until the countdown. `"from": "countdown"` in `POPOUT` is only for re-rendering older reels.
