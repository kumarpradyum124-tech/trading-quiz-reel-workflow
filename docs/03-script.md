# 03: Script

The reel runs **25–30 s**. It follows the short structure below, which the creator chose on 2026-12-16 as a reference. Use it for the timing and the order of beats; write fresh lines for each reel instead of reusing the example wording. Template: `templates/script-template.md`.

**Updated 2026-12-16 (creator):** explain everything on the chart first, then give the answer as the conclusion: clip2 setup, clip3 what happened + pattern name, clip4 why it matters + one rule, clip5 "Isliye sahi jawab hai …" + comment + follow (`ANSWER_CLIP: clip5`). The timing table below is the original reference and no longer decides the order. Never put the answer before its reason (LESSONS L37).

| Target time | Beat | Recorded as | On screen | Speech length |
|---|---|---|---|---|
| 0–3 s | **Hook** | **video** `hook.mp4`, on camera | Full-screen face → a bubble when the chart appears | about 2.5 s of speech + 3 s of silent hold |
| ~3–6 s | **Challenge** | nothing (silence) | Chart + 00:03 → 00:01 countdown, BUY/SELL arrows, the question text. No extra pauses before or after. | 3 s |
| ~6–15 s | **Explanation**: the one key signal | audio `clip2` + `clip3` | Animated markings on that signal (circles, line, zone box), then the **pattern name** label | 4–5 s each at 1.1× |
| ~15–21 s | **Answer + why** | audio `clip4` | Breakout → "SAHI JAWAB: BUY/SELL" → a short "why" caption | 5–6 s |
| ~21–30 s | **Takeaway + CTA** | audio `clip5` | One rule card → "Comment karo!" → "FOLLOW @handle" → disclaimer | 6–8 s |

**Updated 2026-12-25 (creator):** between the hook and the challenge there are now about 3 s of **full chart** (timeframe, volume profile, POC, "Pehle *poora chart* dekho"), with no voice. The countdown and everything after it land about 3.5 s later than in the table.

Notes on the timing:
- The reference puts the challenge at 3–5 s, but the countdown stays at **3 s** (a settled preference), so everything after it lands about 1 s later. That's fine as long as the answer appears by about 21 s and the reel ends by 30 s.
- The file names stay `hook`, `clip2`…`clip5`, so the pipeline in `src/` keeps working. What changes is which clip holds the answer (see docs/05).
- The 2026-12-13 to 2026-12-15 reels (about 41–45 s, three explanation steps before the answer) used the older long structure. Use them for the code and layout, not for the pacing.

## Writing rules
- **Hook source (from 2026-12-17):** use a recorded hook from `templates/hook-library.md`, rotating them, instead of writing a new one per reel.
- **Hook (about 2.5 s):**
  - One or two short lines: speak to the viewer as a trader, show the chart, ask BUY or SELL.
  - Keep a reveal phrase that triggers the chart ("…ye chart dekho", "…ye chart khula hai").
  - End on the question. Write a new hook for each reel; don't reuse one word for word.
- **Explanation (clip2, clip3):** one signal only, the one that decides the answer. clip2 points at it ("Dekho…"), clip3 says what it means and names the pattern ("Isko kehte hain…"). One sentence each, two at most.
- **Answer + why (clip4):** reveal first, then the reason in the same breath: "Sahi jawab hai SELL, kyunki…". No build-up before the reveal.
- **Takeaway + CTA (clip5), in this order:**
  1. one rule viewers can remember, in a single short sentence ("Rule yaad rakho: …")
  2. a short comment prompt ("Tumne kya socha tha? Comment karo")
  3. "aur trading patterns aur concepts ke liye follow kar lo @tradewith_pradyum" (the creator's wording since 2026-12-15)

  Each sentence triggers an overlay.
- **Clarity first:** every line is a complete, natural sentence; never drop words to save time (LESSONS L36). If the full script runs past 30 s, that's acceptable (the creator chose about 38 s on 2026-12-16); keep the answer by about 21 s.
- **Length:** count the words before recording. About 2.5 words per second at 1.1×, so the four voice clips together should total about 55–65 words. Long clips drag even at 1.1× (LESSONS L11).
- **Spelling on screen:** clean Hinglish ("tumhare", "saamne", "kya"). The creator may speak looser; that's fine.

## Older example: the long structure used on 2026-12-13 (ascending triangle)
Kept for reference on wording and overlays. Its pacing (about 41 s, answer after 30 s) is what the short structure replaces.

**Hook (on camera)**
1. "Tum ek trader ho…"
2. "…aur tumhare saamne ye chart open hua hai."
3. "Batao, BUY karoge ya SELL? 3 second hai tumhare paas." *Then hold for 4 s.*

What was **actually recorded:** about 3.7 s of speech, roughly "Tum ek trader ho aur tumhare saamne ye chart open hua hai, tum kya karoge?". The energy dips put the chart-reveal phrase at about 1.6 s and "tum kya karoge" at about 3.25 s in the raw file. This was followed by about 12 s of silent pointing (LESSONS L8).

**Clip 2: resistance.** "Dekho, price upar ek hi level pe teen baar aaya, aur teeno baar reject hua. Ye flat resistance hai, yahan sellers baithe hain."

**Clip 3: higher lows.** "Lekin har baar girne ke baad, price pichhle low se upar hi ruk gaya. Higher lows, matlab buyers har dip pe aur jaldi entry le rahe hain."

**Clip 4: squeeze.** "Ab price resistance ke bilkul neeche squeeze ho raha hai. Sellers kamzor ho rahe hain, buyers push kar rahe hain. Isko kehte hain Ascending Triangle."

**Clip 5: answer and CTA.** "Aur jaise hi resistance toota, seedha breakout upar! Sahi jawab tha BUY. Tumne kya choose kiya? Comment mein batao, aur aise chart quizzes ke liye follow karo @tradewith_pradyum."

**On-screen text:**
- **Hook:** "Tum ek **TRADER** ho…" → "Aur tumhare saamne / ye chart hai…" → "Tum kya **karoge?**"
- **Captions:** "Resistance pe 3 baar / reject hua" · "Har dip pe / higher low" · "Resistance ke / neeche squeeze / ho raha hai"
- **Label:** "ASCENDING TRIANGLE"
- **End:** "✓ SAHI JAWAB: BUY" · "Tumne kya choose kiya? **Comment karo!**" · "**FOLLOW** @tradewith_pradyum" · "Educational purpose only. Not financial advice."
