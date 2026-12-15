# 2026-12-15: Fair Value Gap quiz (voice-driven, face-cam hook, square break-the-frame bubble)

## Brief
- **Pattern:** bullish Fair Value Gap retest. **Answer:** BUY (alternates with the previous SELL reel).
- Settled preferences applied: face-cam hook, rounded-square frame with break-the-frame countdown, 3 s countdown, voice-only explanation at 1.10x with bold voiceover captions, soft music + SFX, safe zone, disclaimer.

## Chart (`configs/fvg.json`)
- Slow uptrend 20-35, then candle 22 (high 40) → impulse candle 23 (36 → 56) → candle 24 (low 51): FVG 40-51.
- Rally to 85 (candle 34), retrace into the gap: candles 50-52 wick to 42.6 and hold (nothing below 40).
- Breakout 55 → 108 over 10 answer candles.
- Step 1 circles the two wicks that bound the gap, step 2 boxes the gap (zone1) out to the current candle, step 3 boxes the retest (zone2, caption right).
- New `cams` knob in render.py sets the step-1/step-2 framing per chart (the default step-1 framing put the rally under the caption).

## Inputs
| Piece | Source | Speech (after prep) | Notes |
|---|---|---|---|
| hook | **reused** `hook.mov` from 2026-12-14 (creator's choice) | 0.20-3.88 s | jump cut 4.133 s (L26); popout masks regenerated |
| clip2-5 | **ElevenLabs** TTS, cloned voice "Pradum 1" (voice_id 929P6enWKTKFlBSKutsv), model eleven_v4, take 1 of 2 | 3 / 3 / 4 / 6 segments | flow "FVG quiz reel voiceover"; word timings saved in `elevenlabs_words.json` |

The handle is spoken as "trade with Pradyum" in the TTS text so it is pronounced, not spelled.

## Anchors (project.json)
circles 4.29 / 5.01 s into clip 2 ("pehle" / "baad"), zone-1 box 0.45 s into clip 3, pattern label 6.95 s into clip 4 ("Fair Value Gap"), breakout 1.7 s into clip 5, follow 9.8 s into clip 5 (its 6th segment; the default index pointed at "Comment mein batao"). End view [31, 64, 540, 815, 0.95].

## v1 timeline (42.8 s, -14.2 LUFS)
| Output time (s) | Event |
|---|---|
| 0.00-0.85 | Full-screen hook, "Tum ek TRADER ho..." |
| 0.85-2.50 | Square bubble, chart builds; zoom to question 2.47 |
| 3.93-6.93 | Countdown with break-the-frame |
| 7.38 | Clip 2: circles 11.67 / 12.39 |
| 14.86 | Clip 3: FVG box 15.31, caption at segment 2 |
| 21.96 | Clip 4: retest box; "FAIR VALUE GAP" label 28.91 |
| 30.28 | Clip 5: breakout 31.98, SAHI JAWAB 34.90, comment 36.42, follow 40.08 |

## Revision log
- 2026-12-15: chart, preview and script sent with the recording brief.
- 2026-12-15: creator chose to reuse the 2026-12-14 hook, then asked for the voiceover to be made with an ElevenLabs clone of their voice. Made a 39 s clone sample from the 2026-12-14 recordings; creator created the clone "Pradum 1"; clips 2-5 generated with it.
- 2026-12-15: **v1** delivered (42.8 s).
- **Creator feedback on v1:** no background music; follow line "trading patterns aur concepts ke liye follow kar lo"; circle frame in the countdown with only the head breaking out.
- 2026-12-15: **v2** delivered (43.4 s, -14.2 LUFS). Clip 5 regenerated with the clone (7 segments; anchors answer 4.58, comment 6.14, follow 10.21, brk 1.75), `MUSIC=0`, `BUBBLE_CORNER` 1.0, head-only pop-out masks.
