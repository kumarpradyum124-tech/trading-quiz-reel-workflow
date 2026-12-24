# 2026-12-24: Volume imbalance and opening gaps quiz, with volume profile (BUY)

## Brief
- **Request:** "Make reel on volume imbalance and opening gaps (NDOG, NWOG) … including volume profile also in the reel".
- **Reading chosen:** one reel, one chart, with the volume profile as the reason for the answer. **Answer:** BUY (the 2026-12-23 reel was SELL).
- Settled preferences applied: circle bubble with head-only pop-out, 3 s countdown, Pradum 1 at 1.10x, voiceover captions, SFX and no music, explain first and answer last, safe zone, disclaimer.
- Definitions checked: LuxAlgo (volume imbalance: body gap, wicks overlap; opening gap: wicks don't touch), Equiti (NDOG / NWOG), TradingView (POC, low-volume nodes). Opening gaps are reference points, not guaranteed reversals, so the rule says "ban sakta hai".

## Chart (`configs/volume_imbalance_gaps.json`)
Volume imbalance between candles 10 and 11 (24.5-30.2); NDOG between 17 and 18 (44-50.6, wicks 44.4 / 50.4); Friday range 54-62; NWOG between 35 and 36 (62-71, wicks 62.4 / 70.8); peak 84; candles 48-50 fill the NWOG; candles 50-52 hold at the POC (59.75, computed); answer runs to 102.
- New engine options: `volume_profile` (computed from the candles), `sessions` (day / week breaks); project.json anchors `sessions`, `vp`, `vp_low`, `vp_poc`, `fvg_out`, `circ_out`; `off` on a `pattern_labels` entry; `|` in caption texts for hand-placed breaks.

## Inputs
| Piece | Source | Speech | Notes |
|---|---|---|---|
| hook | library H007 take 1 | 0.12-2.28 s | `V_AUR` 0.88, `ZOOM_Q` 1.9, `BUILD_SPAN` 1.02 |
| countdown bubble | library B001 (hands together) from 0 s | none | joined at 2.45 s |
| clip2-5 | ElevenLabs Pradum 1, eleven_v4, one take each (about 300 credits), done within 30 s | 4 / 4 / 7 / 4 segments | `MAX_GAP=0.28`; anchors from the word timings |

## v1 timeline (44.4 s, -14.0 LUFS)
| Time (s) | Event |
|---|---|
| 0.0-0.9 | Full-screen hook, "*Top 10%* trader?" |
| 0.9 | Bubble, chart builds 1.1-2.1, zoom 1.9 |
| 2.33-5.33 | Countdown, "*BUY* ya ~SELL?~" |
| 5.78 | Clip 2: circle 7.3, band 8.3, VOLUME IMBALANCE 11.4 |
| 13.22 | Clip 3: day break 13.7, NDOG band 15.9; week break 18.3, NWOG band 20.5 |
| 22.76 | Clip 4: profile 23.1, LOW VOLUME 24.8, POC 28.5, hold circle 31.3, rule 32.3 |
| 36.42 | Clip 5: rally 36.2; SAHI JAWAB 37.1; rule card 37.7; comment 38.6; follow 41.7 |

## Revision log
- 2026-12-24: chart, script and **v1** (44.4 s).
