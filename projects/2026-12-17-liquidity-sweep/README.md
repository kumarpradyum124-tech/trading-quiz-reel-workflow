# 2026-12-17: Liquidity Sweep quiz (BUY)

## Brief
- **Pattern:** bullish liquidity sweep (sweep of three equal lows). **Answer:** BUY (alternates with the 2026-12-16 SELL liquidity grab).
- **Request:** "Take this and make a reel for liquidity sweep" with two uploads: a hook video and a B-roll.
- Settled preferences applied: circle bubble with head-only pop-out, 3 s countdown, Pradum 1 voice at 1.10x, voiceover captions, SFX and no music, explain first and answer last (`ANSWER_CLIP: clip5`), new follow line, safe zone, disclaimer.

## Chart (`configs/liquidity_sweep.json`)
Mirror of `liquidity_grab.json`, rescaled so the range sits mid-frame: decline 64 -> 38, range 35-49 with equal lows at 35 (candles 16, 28, 40), candle 51 sweeps to 28.6 and closes 38.4, breakout to 90 over 10 candles. `cams.hs` [571, 900, 1.6] keeps the decline under the step-1 caption.

## Inputs
| Piece | Source | Speech | Notes |
|---|---|---|---|
| hook | `Edits_Hook_1` (1440x2560 HEVC, beach) | 3 takes of the same line, cuts at 2.30 / 4.83 s | **Take 3 used** (4.9-7.3 s): "Trader ho, is chart par buy karoge ya sell?" (2.1 s). Words from ElevenLabs Scribe. |
| countdown bubble | `Edits_B_roll_1` (9.7 s, silent, hands together) | none | joined after the hook in `in/hook.mp4`; cut at 2.4 s in `HOOK_CUTS` |
| clip2-5 | ElevenLabs "Pradum 1", eleven_v4, take 1 of 2, flow "Liquidity sweep quiz reel voiceover" | 3 / 4 / 6 / 5 segments | |

## On screen (new knobs `hook_text`, `chart_lines`, `question_text` in project.json)
"*TRADER* ho?" -> "Is chart pe…" -> "*BUY* karoge ya ~SELL?~"

## v1 timeline (42.8 s, -14.2 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-0.85 | Full-screen hook, "TRADER ho?" |
| 0.85 | Bubble, chart builds 1.05-2.05, zoom 1.85 |
| 2.39-5.39 | Countdown, B-roll in the circle with head-only pop-out |
| 5.84 | Clip 2: line + circles on "teen baar" |
| 13.34 | Clip 3: sweep box; LIQUIDITY SWEEP label 19.3 |
| 21.77 | Clip 4: why + rule (captions) |
| 34.66 | Clip 5: breakout; SAHI JAWAB 36.2; rule card 36.8; comment 37.1; follow 41.2 |

## Revision log
- 2026-12-17: chart, preview and script sent; creator chose Pradum 1; asked Claude to pick the useful hook lines itself. elevenlabsusercontent.com allowed in the environment for transcription.
- 2026-12-17: **v1** delivered (42.8 s).
