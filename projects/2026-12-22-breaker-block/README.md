# 2026-12-22: Breaker Block quiz (BUY)

## Brief
- **Request:** "Make a reel on Breaker block: a failed order block that flips to the other side".
- **Pattern:** bullish breaker (a failed bearish Order Block). **Answer:** BUY (alternates with the 2026-12-21 SELL BPR).
- Settled preferences applied: circle bubble with head-only pop-out, 3 s countdown, Pradum 1 at 1.10x, voiceover captions, SFX and no music, explain first and answer last, safe zone, disclaimer.

## Chart (`configs/breaker_block.json`)
Decline 78 -> 56; pullback, candle 16 is the last green candle (59.4-67 = the Order Block); drop to 34; rally; candle 39 (56 -> 75) closes above the block; top about 83; candle 51 wicks back to 63.6 inside the zone and 52 closes green at 72.5; breakout to 106.
- New engine options: `fvg_bands[].flip` (band changes colour at `anchors.fvg_flip`, inside clip 4), `zone2_fill: false` (arrow + caption without the grey box), `zone2_caption_size`; `QUESTION_X` in project.json.

## Inputs
| Piece | Source | Speech | Notes |
|---|---|---|---|
| hook | library H006 take 1 "Ye setup bahut traders ka account khaali kar deta hai." | 0.12-2.14 s | `V_AUR` 0.9 instead of the picker's 1.11, so "Dhyan se dekho…" is readable; `BUILD_SPAN` 0.6 |
| countdown bubble | library B002 (hands together) from 0 s | none | joined after the 2.3 s take; `HOOK_CUTS` [2.3] |
| clip2-5 | one MP3 the creator made on elevenlabs.io (Pradum 1, v4, 38.7 s, all four lines) | 3 / 4 / 4 / 4 segments | split at 8.85, 20.90 and 30.55 s; `MAX_GAP=0.30`. No word timings: anchors come from the pauses |

## v1 timeline (39.2 s, -14.1 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-0.9 | Full-screen hook, "Account *khaali*!" |
| 0.9 | Bubble, chart builds 1.1-1.7, zoom 1.75 |
| 2.19-5.19 | Countdown, "Tum kya *karoge?*" |
| 5.64 | Clip 2: circle 7.4, red Order Block band 8.2 |
| 13.32 | Clip 3: circle on the break 14.4, retest arrow 19.2, BREAKER BLOCK label 22.3 |
| 23.51 | Clip 4: band turns green 26.5, rule |
| 31.70 | Clip 5: breakout; SAHI JAWAB 32.4; rule card 33.0; comment 33.8; follow 37.3 |

## Revision log
- 2026-12-22: chart, script and **v1** (39.2 s). ElevenLabs generation was stuck through the connector (L47), so the creator generated the voice on the website.
