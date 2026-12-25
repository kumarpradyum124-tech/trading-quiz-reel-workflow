# 04: Asking for inputs and the recording brief

## 0. Hook, B-roll and voice: no questions needed
- **Voice:** generate clips 2-5 with the ElevenLabs clone "Pradum 1" straight away (voice_id from `creative_list_voices(search="Pradum 1")`, eleven_v4, one flow per reel, LESSONS L30/L35). Never ask which voice.
- **Hook + B-roll:** run `python3 src/library.py pick --pattern "<pattern name>"` (set `LIB` if the library is elsewhere). The pattern decides which hook's promise pays off (docs/09, "How each hook is placed for retention"). It returns the best available take, the matching B-roll, where to start it, and the `project.json` hook timings. Copy the take and the B-roll (from `broll_start`) into `in/hook.mp4` as in LESSONS L39, set `HOOK_CUTS` to the take file's real duration (ffprobe), and paste the printed knobs (`V_AUR`, `V_Q`, `ZOOM_Q`, `BUILD_SPAN`, `T_QTEXT`, `hook_text`, `chart_lines`, `question_text`) into `project.json`. Check stills at 0.3, V_AUR+0.5, ZOOM_Q and the countdown.
- **New clips from the creator:** transcribe with ElevenLabs Scribe (LESSONS L38), save the words as `[{"text", "start"}]`, then `library.py add-hook <file> H###_<look>_<line> <look> "<line>" --words words.json` or `add-broll <file> B###_<look>_<action> <look> "<description>"`. Use the next free ID.
- **When the reel ships:** `library.py used <hook_id> <take> <broll_id> <reel-folder>`, so the next pick rotates.
- Ask for a new hook recording only when every available hook was used in the last reel or none fits; then send the hook-library brief (`templates/hook-library.md`).

## 1. Ask once (LESSONS L5)
Use `templates/inputs-questionnaire.md`: two AskUserQuestion cards of up to 4 questions each, sent back-to-back. Skip anything already settled in CLAUDE.md → "Preferences already given". For a repeat reel, that usually leaves only:
- **pattern** and answer (or "you pick")
- **chart source:** design a chart for the pattern / a real chart (symbol, timeframe and date, or a screenshot) / the same chart as before
- anything **new** the creator wants this time (a different CTA, collab handle, or language)

## 2. Send the preview, the script and the brief in one message
Attach the 5-panel chart preview (docs/02), then paste the script (docs/03) and the brief below. The ready-to-send message is in `templates/recording-brief-message.md`.

### Shooting the hook (video)
- **Camera:** vertical, 1080p or 4K at 30 fps. Phone on a stand at eye level; back camera if possible.
- **Framing:** head and shoulders, face slightly above centre. Keep your head roughly in place, because it gets cropped into a circle.
- **Light:** face the light (a window or lamp) and avoid a bright window behind you. A plain background works best. A dark or solid t-shirt suits the black theme.
- **Delivery:** look into the lens, with high energy and a half-second pause between lines.
- **The hold:** after the last line, **stay quiet on camera for about 8 s**. That footage plays inside the bubble during the full-chart view and the countdown.
- **Takes:** record 2–3 and send the best.

### Recording the voice clips (audio): only if the creator asks to record instead of ElevenLabs
- **Same mic for everything**, hook included, so the voice matches (LESSONS L9). Earphones with a mic work, or the phone held 20–30 cm from the mouth.
- **Room:** quiet, with the fan and AC off. Soft furnishings help.
- **Files:** **one file per clip** (clip2 … clip5), with about 1 s of silence at the start and end. Re-record any clip with a stumble.
- **Pace:** speak briskly. (Long pauses get cut down to 0.4 s and the clips are sped up to 1.1×, but a naturally brisk delivery sounds best.)

### What to send
- Attach the files **as files**: `hook` (video), `clip2`, `clip3`, `clip4`, `clip5` (any audio format).
- Don't send them through WhatsApp first, because it compresses them.

## 3. When the files arrive
1. Copy the uploads into a work folder: `in/hook.mp4`, `in/clip2.m4a` … (uploads are read-only).
2. Run `ffprobe` on each file: duration, resolution, fps, codec, pixel format and colour transfer (check it isn't HDR/HLG).
3. Run `silencedetect` and an energy profile to find where the speech is, and note anything unexpected (a shorter hook, long silences, noise).
4. Look at a 9-frame contact sheet of the hook (framing, light, gestures) before deciding the bubble position.
