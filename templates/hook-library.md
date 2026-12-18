# Hook library: record once, reuse on any chart

Why this exists: the creator's reels keep under 50% of viewers and more than 50% skip (2026-12-17). Most of those viewers leave in the first 1–3 seconds. The old hook ("Tum ek trader ho, aur tumhare saamne ye chart open hua hai…") spends about 0.85 s on a face with no chart, and about 3.9 s before the question.

Every hook below is **pattern-neutral**: it works for BUY or SELL and for any pattern, so one recording session covers many reels. Rotate them, and track which ones hold viewers best in Instagram insights (3-second hold and skip rate).

## What makes these hooks work (research, Dec 2026)
- **Words and chart from frame 1.** No "hi", no name, no lead-in. Start speaking on the first frame, and have the chart visible by about 0.5 s (set `V_AUR` to about 0.3 s, the first word).
- **Curiosity gap or challenge.** Each line opens a question that only the end of the reel answers.
- **Loss and ego.** "Most traders get this wrong" and "only some get it right" stop the scroll better than a neutral question.
- **2.5 s or shorter.** The countdown must start by about 3 s.
- **Commitment.** Asking for a guess makes people stay for the answer and comment.

Sources: [Metricool on retention and skip rate](https://metricool.com/instagram-reel-analytics/), [Hook engineering, first 3 seconds](https://dev.to/bulkdl/hook-engineering-the-science-of-the-first-3-seconds-in-short-form-video-2026-2jp9), [OpusClip hook formulas](https://www.opus.pro/blog/instagram-reels-hook-formulas), [async on why people drop off](https://async.com/blog/reel-retention-tips/).

## The 10 hooks
All 10 are now recorded (2026-12-18) and live in the library as H001 and H003–H011 (docs/09-hook-library.md). The table below is the original brief.
| # | File | Say (Hinglish) | On-screen text (2 phrases) | Type |
|---|---|---|---|---|
| 1 | hook01 | "90% traders is chart pe galat side lete hain. Tum?" | "90% traders *galat* hain…" → "Tum?" | loss + ego |
| 2 | hook02 | "Sirf 3 second hain. BUY ya SELL?" | "Sirf *3 second*" → "BUY ya SELL?" | urgency |
| 3 | hook03 | "Pehla instinct mat suno. Ye chart dhyan se dekho." | "Pehla instinct *mat suno*" → "Dhyan se dekho" | pattern interrupt |
| 4 | hook04 | "Ye setup bahut traders ka account khaali karta hai." | "Ye setup *account khaali* karta hai" | loss / fear |
| 5 | hook05 | "Sahi jawab diya, to tum top 10% trader ho." | "Sahi jawab = *top 10%*" | ego challenge |
| 6 | hook06 | "Ruko! Trade lene se pehle ye chart dekho." | "*Ruko!*" → "Trade se pehle ye dekho" | stop-the-scroll |
| 7 | hook07 | "Comment mein BUY ya SELL likho, phir answer dekho." | "Comment mein likho:" → "BUY ya SELL?" | commitment |
| 8 | hook08 | "Is chart mein ek clue chhupa hai. Dhundh paoge?" | "Ek *clue* chhupa hai" → "Dhundh paoge?" | curiosity |
| 9 | hook09 | "Ek candle ne poora game badal diya. Kaunsi?" | "Ek candle ne *game badal diya*" → "Kaunsi?" | curiosity |
| 10 | hook10 | "Market abhi khula hai. Tumhara move kya hai?" | "Market *khula* hai" → "Tumhara move?" | role-play |

`*word*` = green on screen. Hooks 4 and 9 suit reversal and trap patterns best (liquidity grab, double top, failed breakout). The others fit every pattern.

## How to record (one session, all 10)
- Same setup as before: vertical 1080p or 4K at 30 fps, phone at eye level, head and shoulders, face slightly above centre, facing the light. Use the same place and mic each time so any hook matches any reel.
- **Start talking immediately** after you press record and wait 1 s. Speak fast, with energy, in one breath where possible (2.5 s or less).
- Point down at the chart, or lean in, on the second phrase: that's where the chart appears.
- After the line, **stay quiet and look into the lens for 3 seconds** (this plays in the circle during the countdown). Small reactions are fine: raised eyebrow, a nod, a "hmm" face. Keep your hands low; only your head breaks the frame.
- One file per hook, named `hook01` … `hook10`. 2 takes each; send the better one. Wear 2–3 different t-shirts across the session so back-to-back reels don't look identical.

## How to use one (for Claude)
- Copy the hook to `in/hook.mp4`. Run the energy profile: `HOOK_T0` about 0.1 s before the first word, `V_AUR` on the first word (chart appears almost at once), `V_Q` on the last phrase. Check for jump cuts (L26).
- Set the two on-screen phrases from the table (`SP_HOOK` text and `CHART_LINES` in `compose.py`, or project.json once it has hook-text knobs).
- Log in the project README which hook was used, so its retention can be compared later.

## Recorded hooks on file
`templates/recorded-hooks.md` lists every hook and B-roll the creator has already recorded (video files in the project's `hooks/clips/` folder), with the best take, cut points, `project.json` timings and rotation advice. Check it before asking for a new recording.
