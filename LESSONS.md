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

## HeyGen avatar

### L24. The HeyGen API wallet was empty
- **What happened:** the avatar hook was refused with `insufficient_credit` twice. The API key spends a separate API wallet, not the credits of the HeyGen plan.
- **Cost:** two blocked deliveries and two round trips with the creator.
- **Rule:** use the creator's HeyGen connector (it shows up as "HeyGen Computer"), which spends plan credits. Check `get_account_info` first. A 6 s Avatar 6 Turbo clip at 1080p cost 2 credits. Only use the CLI and API key if `heygen auth status` shows a balance above 0.

### L25. HeyGen speech gives word timings
- **What happened:** `heygen model audio tts create --model heygen-voice-1-turbo-free --language hi --with-timestamps` spoke the hook in the creator's cloned voice and returned a start and end time for every word. The free model stops after 3 generations per workspace, and all 3 are used.
- **Cost:** none.
- **Rule:** for generated voice, time the on-screen text from word timings instead of silence detection (L7 still applies to recorded clips). Write the spoken text in Devanagari with the English words in Latin script; keep the on-screen text in Roman Hinglish. About 14 words is 5 s, 17 words is 6 s.

### L26. The usual hook text position covers the avatar's mouth
- **What happened:** the "Pradum Kumar" look is framed closer than the creator's phone footage, so text at y 1140 (docs/06) would sit on the mouth. Caught on stills.
- **Cost:** none.
- **Rule:** for this look, put hook text on the wall above the head: one line at y 345, or two lines at y 300 and 395, 76 to 84 px.

### L27. The generated hook voice was flat and slow
- **What happened:** the creator said the 6 s hook was "too slow" and sent a reference reel that ranks deliveries: rushing is bad, tone + rhythm is best. The 6 s voice had 1.1 s of pauses inside it, and its highest pitch was on "karoge", not on "SELL".
- **Cost:** a full revision (v2).
- **Rule:** write each hook line as: strong first word, 5 to 9 quick flat syllables, one stressed word, a short tail. Then check the voice before rendering:
  - only one real pause (0.3 to 0.4 s, between the two lines)
  - each stressed word held 0.45 to 0.6 s, with its pitch 5 to 6 semitones above the median and higher than every word around it
  - the overall median pitch still at the creator's normal level (about 185 Hz)

  Fix a wrong word stress with Praat (`parselmouth`): change the pitch and length word by word, by 6 semitones at most. `projects/2026-12-26-avatar-hook/shape_voice.py` shows how. Don't write the stressed word in CAPITALS to make the voice hold it: that breaks its vowel (L29). The `[excited]` tag adds stress but slows everything down.

### L28. Lip-sync to the creator's own recording when the rhythm matters most
- **What happened:** the AI voice needed three takes and hand-shaping to reach the wanted rhythm.
- **Cost:** 2 credits of voice takes.
- **Rule:** offer first to lip-sync the avatar to the creator's own phone recording of the line (`audioAssetId`). It keeps their real timing and energy.

### L29. "CHART" and "SELL" were mispronounced in v2
- **What happened:** the creator said the pronunciation was off, "especially chart and sell". Those words were typed in CAPITALS, and HeyGen's voice changed their vowels: CHART measured F1 about 400 Hz (it should be about 750, an open "aa"), and SELL measured about 300 (it should be about 600). The voice was also joined from two takes and re-pitched word by word. HeyGen's automatic subtitles still showed every word as correct.
- **Cost:** another revision (v3).
- **Rule:**
  - Never use CAPITALS in the text sent to the voice. Capitals are for on-screen text only.
  - Write Hindi words in Devanagari and English words in lowercase, and set `pronunciationDictionary` for the key words: `chart` = `/tʃɑːrt/`, `sell` = `/sɛl/`. A dictionary with five Indian-style entries (`ʈ`, `ɖ`, `aːj`) was rejected as invalid, at no cost.
  - Use one take. Shorten only the silences; don't stretch, re-pitch or join words.
  - Correct subtitles don't prove correct pronunciation. Measure the vowels of the key words (Praat formants) and ask the creator to listen.
