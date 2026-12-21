# 2026-12-18: Inverse FVG quiz (SELL)

## Brief
- **Request:** "Make a reel on IFVG" (no uploads; everything from the library and the Pradum 1 clone).
- **Pattern:** inverse fair value gap. A bullish FVG is closed through by a big red candle, price pulls back into the gap from below and is rejected. **Answer:** SELL (alternates with the 2026-12-17 BUY liquidity sweep).
- Settled preferences applied: circle bubble with head-only pop-out, 3 s countdown, Pradum 1 at 1.10x, voiceover captions, SFX and no music, explain first and answer last (`STRUCTURE: short`, `ANSWER_CLIP: clip5`), new follow line, safe zone, disclaimer.

## Chart (`configs/ifvg.json`)
Base climb 44 -> 61, displacement candle 16 (62.6 -> 79) leaves the gap 63.5 (high of 15) to 71.5 (low of 17); top at about 91; candle 36 closes at 57, below the gap; drift to 49; pullback into the gap, candle 51 wicks to 69.4 and 52 closes red at 60; breakdown to 28. Step 1: two dashed lines on the gap edges + circles on candles 15 and 17. Step 3: zone 2 is the gap band from the break candle to the retest (35.4-52.6). `cams` hs [400, 960, 1.3], liq [400, 836, 1.4] (the default liq framing pushed the caption off the right edge in the preview). `END_VIEW` [31, 60, 540, 800, 0.85].

## Inputs
| Piece | Source | Speech | Notes |
|---|---|---|---|
| hook | library H010 take 1 "Is chart mein ek clue chhupa hai, dhundh paoge?" | 1 segment, 0.12-1.9 s | picked by `library.py pick --pattern "Inverse FVG (IFVG)"` (curiosity hook, hidden-cue pattern) |
| countdown bubble | library B004 (thinking pose) from 0 s | none | joined after the 1.9 s take; `HOOK_CUTS` [1.9] |
| clip2-5 | ElevenLabs "Pradum 1", eleven_v4, take 1 of 2, flow "IFVG quiz reel voiceover" | 3 / 3 / 5 / 4 segments | raw 8.08 + 11.04 + 11.04 + 8.32 s |

`HOOK_GAIN_DB=0` for `audio_voice.py`: library hooks are normalised by `prep_voice.py` like the clips, so the +2.7 dB for the old outdoor hook (L9) isn't needed.

## v1 timeline (40.5 s, -14.1 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-1.2 | Full-screen hook, "Ek *clue* chhupa hai" |
| 1.2 | Bubble, chart builds 1.4-2.2, "Dhundh paoge?" typed, zoom 1.8 |
| 1.95-4.95 | Countdown, "BUY ya SELL?", B004 in the circle with head-only pop-out |
| 5.4 | Clip 2: circles 8.35 / 8.7, gap lines 8.85 |
| 12.68 | Clip 3: gap box 14.9; INVERSE FVG label 19.8 |
| 22.55 | Clip 4: support -> resistance + rule (captions) |
| 32.38 | Clip 5: breakdown; SAHI JAWAB 34.0; rule card 34.6; comment 34.8; follow 39.1 |

## Revision log
- 2026-12-18: chart, script, voice and **v1** delivered (40.5 s) in one pass, no questions needed.
