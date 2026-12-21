# 2026-12-18: Inducement (IDM) quiz (BUY)

## Brief
- **Request:** "Make another reel on Inducement (IDM)" (no uploads; hook and B-roll from the library, voice from the Pradum 1 clone).
- **Pattern:** inducement. The first pullback low in an uptrend looks like support; price sweeps it, taps the demand zone at the rally's origin and rejects. **Answer:** BUY (alternates with the 2026-12-18 SELL IFVG). The trap is that the chart shows lower lows, so the instinct says SELL.
- Settled preferences applied: circle bubble with head-only pop-out, 3 s countdown, Pradum 1 at 1.10x, voiceover captions, SFX and no music, explain first and answer last (`STRUCTURE: short`, `ANSWER_CLIP: clip5`), new follow line, safe zone, disclaimer.

## Chart (`configs/inducement.json`)
Base 36-39, last red candle 6 (34.6-38.9) is the demand-zone origin; impulse to 68; first pullback with the IDM low at candle 19 (58.0); rally to 79; decline breaks the IDM at candle 40; drift to 44; candle 51 dips to 38.6, candle 52 wicks to 35.6 and closes green at 44.6; rally to 90. Step 1: circle on candle 19 + dashed line at 57.6 (the stop level). Step 3: zone 2 is the demand band 34.6-40.5 from candle 5.6 to 52.6. `cams` hs [500, 880, 1.4] (the default put the rally top under the step-1 caption), liq [420, 930, 1.05] (L43). `END_VIEW` [31, 62, 540, 820, 0.85].

## Inputs
| Piece | Source | Speech | Notes |
|---|---|---|---|
| hook | library H005 take 1 "Pehle instinct mat suno, ye chart dhyan se dekho." | 1 segment, 0.12-2.3 s | `library.py pick --pattern "Inducement (IDM) trap"`: pattern-interrupt hook for a trap where the obvious answer is wrong |
| countdown bubble | library B002 (hands together) from 0 s | none | joined after the 2.5 s take; `HOOK_CUTS` [2.5] |
| clip2-5 | ElevenLabs "Pradum 1", eleven_v4, take 1 of 2, flow "Inducement quiz reel voiceover" | 3 / 5 / 6 / 4 segments | raw 10.4 + 10.9 + 15.4 + 8.6 s; `MAX_GAP=0.30` |

Hook timings from the picker were changed after stills: `V_Q` 1.95 -> 2.35, `ZOOM_Q` 2.3, `T_QTEXT` 2.6, so "Ye chart dhyan se dekho…" stays readable while it's spoken (L42 check).

## v1 timeline (45.5 s, -14.1 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-1.18 | Full-screen hook, "Instinct *mat suno!*" |
| 1.18 | Bubble, chart builds 1.38-2.28, "Ye chart dhyan se dekho…", zoom 2.3 |
| 2.35-5.35 | Countdown, "BUY ya SELL?", B002 in the circle with head-only pop-out |
| 5.8 | Clip 2: IDM circle 8.65, stop-loss line 13.0 |
| 14.82 | Clip 3: demand-zone box 19.3; INDUCEMENT (IDM) label 22.3 |
| 24.26 | Clip 4: trap + rule (captions) |
| 37.39 | Clip 5: rally; SAHI JAWAB 38.1; rule card 38.7; comment 39.7; follow 44.0 |

## Revision log
- 2026-12-18: chart, script, voice and **v1** delivered (45.5 s) in one pass, no questions needed.
