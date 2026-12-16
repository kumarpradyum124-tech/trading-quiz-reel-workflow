# 2026-12-16: Liquidity Grab quiz (first reel in the 25-30 s short structure)

## Brief
- **Pattern:** bearish liquidity grab (sweep of equal highs). **Answer:** SELL (alternates with the FVG BUY).
- **New this time:** the short structure from docs/03 (hook, countdown, one key signal, answer + why by ~18 s, rule + CTA, 29.8 s total). Built with `"STRUCTURE": "short"` in `project.json`.
- Settled preferences applied: circle bubble with head-only break-the-frame, 3 s countdown, voice-only explanation at 1.10x, bold voiceover captions, SFX and no music, new follow line, safe zone, disclaimer.

## Chart (`configs/liquidity_grab.json`)
- Rally 17 → 76, then a range 61-80 with three equal highs at 80 (candles 16, 28, 40); nothing above 79.4 between them (`clamp_ranges`).
- Candle 51 sweeps to 88.5 and closes red at 75.5 (back under the level); candle 52 confirms down to 70.
- Breakdown 66 → 32 over 10 answer candles.
- Step 1: dashed line at 80.6 + 3 circles. Step 2: none (`zone1` null). Step 3: box on the sweep wick, caption to the right.

## Inputs
| Piece | Source | Speech (after prep) | Notes |
|---|---|---|---|
| hook | **reused** `hook.mov` from 2026-12-14 (creator's choice) | 0.20-3.88 s | jump cut 4.133 s (L26); face track and head-only masks regenerated |
| clip2-5 (v2) | **ElevenLabs** "Pradum 1" (929P6enWKTKFlBSKutsv), eleven_v4, take 1 of 2, flow "Liquidity grab quiz reel voiceover" | 3 / 4 / 3 / 6 segments | v1 used a 50-word script and `MAX_GAP=0.30`; v2 the full-sentence script (L36) |

## Anchors (project.json)
circles 0.45/0.8/1.15 s into clip 2 ("teen baar"), sweep box 0.3 s into clip 3, pattern label on clip 3's last segment ("Ye hai Liquidity Grab"), breakout at the start of clip 4, SAHI JAWAB 1.02 s into clip 4 ("SELL"), why card 1.54 s ("kyunki"), rule card at clip 5 start, comment 3.88 s ("Tumne kya socha"), follow 7.0 s ("follow kar lo"). `LEAD_IN` 0.45, `END_TAIL` 0.8. End view [34, 60, 500, 770, 0.92].

## v1 timeline (29.8 s, -14.3 LUFS)
| Output time (s) | Event |
|---|---|
| 0.00-0.85 | Full-screen hook |
| 0.85-2.50 | Circle bubble, chart builds; zoom to question 2.47 |
| 3.93-6.93 | Countdown with head-only pop-out |
| 7.38 | Clip 2: line + circles 7.8-8.5 |
| 11.45 | Clip 3: sweep box 11.75; "LIQUIDITY GRAB" 15.63 |
| 17.34 | Clip 4: breakdown; SAHI JAWAB 18.36; why card 18.88 |
| 20.66 | Clip 5: rule card 20.72; comment 24.54; follow 27.66 |

## Revision log
- 2026-12-16: chart, preview and script sent; creator chose the old hook + Pradum 1 voice.
- 2026-12-16: **v1** delivered (29.8 s, shortened script to fit 30 s).
- **Creator feedback on v1:** "You are not explaining clearly and you are skipping words." (Audio check: no words were cut by pause tightening; the script itself was telegraphic.) Creator chose full sentences at about 38 s over the 30 s cap.
- 2026-12-16: **v2** delivered (38.4 s, -14.1 LUFS, SAHI JAWAB at 21.3 s). Clips 2-5 regenerated in full sentences (3 / 4 / 3 / 6 segments), `MAX_GAP` back to 0.40, anchors: circles 1.15/1.5/1.85, liq_box 0.7, answer 1.05, why 1.8, comment 5.88, follow 9.9; rule card split into 2 lines (one line ran into the icon column).
- **Creator feedback on v2:** "You put answer too quickly and explain the concept later, that is not right. Explain everything on the chart first, and then give the answer."
- 2026-12-16: **v3** delivered (41.1 s, -14.2 LUFS). Clip 4 now explains why the breakout was fake and gives the rule; clip 5 starts with "Isliye sahi jawab hai SELL". New knob `"ANSWER_CLIP": "clip5"` (breakdown, answer and rule card on clip 5; no why card; voiceover captions run through clip 4). Clips 2-3 kept from v2; clip 4 (6 segments) and clip 5 (4 segments) regenerated. Anchors: answer 1.5 ("SELL"), rule = answer + 0.6, comment 2.42, follow 6.0.
