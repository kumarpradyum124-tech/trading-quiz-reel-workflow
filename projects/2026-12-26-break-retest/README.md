# 2026-12-26: Break and retest quiz (BUY)

## Brief
- **Request:** "Make second video by taking this hook", with `Trading_Quiz_Hook_v3.mp4` attached. Read as idea 2 on the 25 Dec list: break and retest, answer BUY.
- First reel with the HeyGen avatar hook. Settled preferences applied; no questions asked.

## Chart (`configs/break_retest.json`, 15 MIN)
Three touches of 61-62 (candles 9, 22, 34); breakout candle 40; rally to 84; pullback to the level; candle 53 (green, on the level) is the last question candle; the answer runs to 97. The level is one `fvg_bands` band with `flip`: red until "support" in clip 4, then green.

## Inputs
| Piece | Source | Notes |
|---|---|---|
| hook | the clean HeyGen render of hook v3 (same picture, no burned-in text), audio from the delivered file | speech 0.10-2.68 and 3.02-4.72 s; text redrawn by `compose.py` |
| countdown bubble | new HeyGen clip of the same look, lip-synced to 4.6 s of silence | joined at 4.8 s |
| clip2-5 | ElevenLabs Pradum 1, eleven_v4, one take each (about 260 credits) | 4 / 3 / 5 / 4 segments, `MAX_GAP=0.28`; anchors from the word timings |

## v1 timeline (40.4 s, -14.0 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-1.05 | Full-screen hook |
| 1.05-4.7 | Bubble; candles, timeframe, profile and POC build; "Jaldi batao…" at 2.97 |
| 4.77-7.77 | Countdown; zoom at 5.17 |
| 8.2 | Clip 2: resistance 9.3, three circles 10.4, breakout candle 12.1, name 15.0 |
| 16.1 | Clip 3: pullback line 17.5, retest candle 20.0, name 22.1 |
| 23.6 | Clip 4: level turns green 26.2; rule 27.4 |
| 32.6 | Clip 5: rally 32.3; SAHI JAWAB 33.3; rule card 33.9; comment 34.8; follow 37.5 |

## Revision log
- 2026-12-26: chart, script and **v1** (40.4 s).
- 2026-12-26, creator on v1: "Every thing is ok just when you bring my face in the circle and i am [talking] at that time my face is half seen … make my face break the circle at that time".
- **v2** (40.4 s): the head comes out of the circle from 1.2-1.65 s, through the talking part and the countdown. Nothing else changed.
