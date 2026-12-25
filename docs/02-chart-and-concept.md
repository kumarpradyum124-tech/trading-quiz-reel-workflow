# 02: Concept and chart design

## Pick the pattern and the answer
One reel teaches one pattern. Pick a pattern with a clear answer:

| Pattern | Answer | What the 3 steps show |
|---|---|---|
| Ascending triangle | BUY | 1. flat resistance, 3 rejections (circles + dashed line) · 2. higher lows (rising trendline) · 3. squeeze under resistance (box) |
| Head and shoulders, failed | BUY | 1. 3 peaks (circles) · 2. support zone held (box + brace) · 3. reclaimed the liquidity zone (box + arrow) |
| Double top | SELL | 1. 2 tops (circles) · 2. neckline break (box + brace) · 3. retest rejected (box + arrow) |
| Bull flag, double bottom, descending triangle, … | — | Same three-step logic: structure → key level → trigger |

Rotate patterns, and alternate BUY and SELL answers, so the audience can't guess.

## Design the candles (`configs/<name>.json`)
- **Price scale:**
  - 0 is the bottom of the full view and about 100 is its top. The breakout may reach about 120–125.
  - In world units, `y = 1512 − 8.09 × price` and `x = 12 + 16.6 × index`.
- **Candle count:** about 53 *question* candles (`quiz_candles`), then about 10 *answer* candles (the breakout).
- **`closes`:** hand-written, so the pattern reads instantly. Make the key touches exact with `high_overrides` and `low_overrides`. Cap stray wicks with `clamp_ranges`, for example "nothing above resistance before the breakout".
- **Annotations:**
  - `circles`: `[candle, price]` centres, about 3.5 below the peak high. Add a radius, or two radii for an ellipse, to mark one or two candles (LESSONS L58)
  - `lines`: `{from: [i, p], to: [i, p], step: 1|2|3, dash}`, for trendlines and levels
  - `zone1`: a box with a brace. Use `null` when step 2 is a line instead; then set `zone1_caption_at`.
  - `zone2`: a box with an arrow and a caption
  - `fvg_bands`: coloured FVG bands behind the candles, `[{"from": i0, "to": i1, "lo": p, "hi": p, "color": "green"|"red"}]`, wiped in on `anchors.fvg` (offsets in clip 2). Use for FVG, IFVG and BPR charts (LESSONS L46; example `configs/bpr.json`). Add `"label": "NAME"` (and `"label_at": [i, p]`) to name a zone on the chart (LESSONS L50).
  - `sessions`: dotted day / week breaks with a name on each side, for opening gaps (NDOG, NWOG)
  - `volume_profile`: volume-by-price bars computed from the candles, with a low-volume tag and a gold POC line (LESSONS L54; example `configs/volume_imbalance_gaps.json`)
- **`timeframe` (required since 2026-12-25):** `"15 MIN"`, `"1 HOUR"`… shown under the title for the whole reel. Keep it consistent with the chart: with `sessions`, the candles per day must be plausible for it.
- **Full-chart volume profile (automatic):** computed from the question candles, or from the `volume_profile` range when the chart has one, so both show the same POC. Override with `quiz_profile` (`from`, `to`, `lo`, `hi`, `bin`). Check that the POC doesn't contradict the answer you teach, and shape the closes if it does.
- **Captions:** 22 characters or fewer per line. A caption to the right of a zone gets 14 or fewer per line, in 3 lines (LESSONS L17).
- **Instagram layout:**
  - `"header_y": [262, 352]` and `"caption_y": 474` keep the header out of the top 220 px
  - `timer_backing` 0.8 if candles sit behind the countdown box

### The ascending triangle used on 2026-12-13
See `configs/ascending_triangle.json`:
- rally from 15 to about 77
- resistance at 80, touched by candles 16, 29 and 42
- higher lows at 52 (candle 22), 61.4 (34) and 69.6 (45)
- squeeze at 73–79.6 (candles 47–52)
- breakout to 118
- step 1 draws a dashed line at 80.6 plus 3 circles
- step 2 draws a line from (20.5, 50.6) to (54, 76.1)
- step 3 boxes candles 46.6–52.6

## Preview before anything else
```bash
QUIZ_CONFIG=configs/<name>.json python3 src/render.py stills 3.0 5.6 12.9 15.9 18.9 20.5
```
1. Make a 5-panel sheet showing the question, step 1, step 2, step 3 and the answer.
2. Label each panel and send it to the creator. They rehearse from it, so the voiceover matches what's on screen.
3. Check each panel:
   - the circles sit on the touches
   - lines don't cut through bodies
   - captions don't sit on candles
   - nothing runs off the edges
