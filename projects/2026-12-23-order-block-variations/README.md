# 2026-12-23: Order block variations quiz (SELL)

## Brief
- **Request:** "Make a reel on Mitigation, rejection and propulsion blocks: variations on the order block".
- **Reading chosen:** one reel that shows all three on one chart, not three reels. **Answer:** SELL (alternates with the 2026-12-22 BUY breaker).
- Settled preferences applied: circle bubble with head-only pop-out, 3 s countdown, Pradum 1 at 1.10x, voiceover captions, SFX and no music, explain first and answer last, safe zone, disclaimer.
- Definitions checked against LuxAlgo's concept pages (mitigation, propulsion). Rejection block uses the common wick-to-body zone; one TradingView guide marks only the candle's high.

## Chart (`configs/order_block_variations.json`)
Rally to a wick high of 99 (candle 13, zone 87-99); low 58.6 (21); lower high, last green candle 28 (zone 71.8-80.4); break to about 47; candle 43 trades up into the mitigation zone and is the propulsion block (65.4-75.4); drop; candles 51-52 retest it; answer falls to 27.
- New engine options: `fvg_bands[].label` / `label_at` / `label_size`; project.json `views` (one camera per clip), `pattern_labels` (several name pills), and `["clip3", 1.2]` anchors for `circles` and `fvg`.

## Inputs
| Piece | Source | Speech | Notes |
|---|---|---|---|
| hook | library H003 take 1 | 0.10-2.86 s | `V_AUR` 1.1, `ZOOM_Q` 2.4, `BUILD_SPAN` 1.1 |
| countdown bubble | library B004 (thinking) from 4.0 s | none | joined at 3.05 s |
| clip2-5 | ElevenLabs Pradum 1, eleven_v4, one take each (288 credits), completed within about a minute | 4 / 3 / 6 / 4 segments | `MAX_GAP=0.30`; anchors from the word timings |

## v1 timeline (41.6 s, -14.1 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-1.1 | Full-screen hook, "90% *galat* hain…" |
| 1.1 | Bubble, chart builds 1.3-2.4, zoom 2.4 |
| 2.91-5.91 | Countdown, "Aur *tum?* BUY ya SELL?" |
| 6.36 | Clip 2: wick circle 8.1, zone 11.6, REJECTION BLOCK 12.1 |
| 13.34 | Clip 3: broken low 16.0, circle 18.2, zone 18.9, MITIGATION BLOCK 19.3 |
| 20.54 | Clip 4: circle 21.1, zone 24.8, PROPULSION BLOCK 25.3, retest circle 27.1, rule 29.4 |
| 33.76 | Clip 5: fall 33.5; SAHI JAWAB 34.5; rule card 35.1; comment 36.0; follow 39.1 |

## Revision log
- 2026-12-23: chart, script and **v1** (41.6 s).
