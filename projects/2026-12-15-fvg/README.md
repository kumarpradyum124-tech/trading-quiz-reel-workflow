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

## Revision log
- 2026-12-15: chart, preview and script sent with the recording brief.
