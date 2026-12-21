# 2026-12-21: Balanced Price Range (BPR) quiz (SELL)

## Brief
- **Request:** "Make a reel on BPR (Balanced Price Range): where a bullish and a bearish FVG overlap" (no uploads; hook and B-roll from the library, voice from the Pradum 1 clone).
- **Pattern:** bearish BPR. **Answer:** SELL (alternates with the 2026-12-18 BUY inducement).
- Settled preferences applied: circle bubble with head-only pop-out, 3 s countdown, Pradum 1 at 1.10x, voiceover captions, SFX and no music, explain first and answer last (`STRUCTURE: short`, `ANSWER_CLIP: clip5`), new follow line, safe zone, disclaimer.

## Chart (`configs/bpr.json`)
Climb 41 -> 57.5; displacement candle 15 (57.8 -> 75) leaves the bullish FVG 59 (high of 14) to 69 (low of 16); top about 86; decline to candle 29 (low 72); displacement candle 30 (73.4 -> 57) leaves the bearish FVG 63 (high of 31) to 72 (low of 29); drift to 44; pullback, candle 51 wicks to 67.8 inside the overlap and 52 closes red at 59.6; breakdown to 27. **BPR = 63-69.**
- New engine feature: `fvg_bands` (render.py) draws coloured gap bands behind the candles, wiped in left to right; where they overlap the colours mix. Timed per band with `anchors.fvg` (offsets inside clip 2) in project.json.
- Step 1: green band from candle 14, red band from 29, circles on candles 15 and 30; the top caption is timed with the new `anchors.hs_cap` (after the red gap appears). Step 3: zone 2 is the overlap 63-69 from candle 30.4 to 52.6.
- `cams` hs [470, 900, 1.25], liq [400, 836, 1.4]. `END_VIEW` [31, 60, 540, 800, 0.85].

## Inputs
| Piece | Source | Speech | Notes |
|---|---|---|---|
| hook | library H004 take 1 "Sirf teen second hai, buy ya sell." | 1 segment, 0.12-1.98 s | `library.py pick` (never used, highest delivery score); `BUILD_SPAN` 0.9 -> 0.6 so the zoom lands on built candles (L42 check) |
| countdown bubble | library B001 (hands together) from 4.0 s | none | joined after the 2.17 s take; `HOOK_CUTS` [2.15] |
| clip2-5 | ElevenLabs "Pradum 1", eleven_v4, 1 take each, flow "BPR quiz reel voiceover" | 5 / 3 / 5 / 4 segments | raw 11.7 + 9.8 + 11.3 + 8.3 s; `MAX_GAP=0.30`; 77 words in clips 2-4 |

## v1 timeline (41.0 s, -14.1 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-1.21 | Full-screen hook, "Sirf *3 second!*" |
| 1.21 | Bubble, chart builds 1.41-2.2, zoom 1.81 |
| 2.03-5.03 | Countdown, "BUY ya SELL?", B001 in the circle with head-only pop-out |
| 5.48 | Clip 2: green circle 7.1, green band 7.9; red circle 11.1, red band 12.6; caption 11.5 |
| 15.09 | Clip 3: overlap box 16.1; BALANCED PRICE RANGE label 22.0 |
| 23.59 | Clip 4: resistance + rule (captions) |
| 33.03 | Clip 5: breakdown; SAHI JAWAB 34.6; rule card 35.2; comment 35.4; follow 39.3 |

## Revision log
- 2026-12-21: chart, script, voice and **v1** delivered (41.0 s) in one pass, no questions needed.
