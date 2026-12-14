# 2026-12-13: Ascending triangle quiz (voice-driven, face-cam hook)

## Brief
- **Pattern:** ascending triangle. **Answer:** BUY.
- **Handle:** @tradewith_pradyum. **On-screen text:** Hinglish (Roman).
- **Hook:** on camera on the beach (red t-shirt). At "…ye chart open hua hai" the creator shrinks into a bubble and the chart builds.
- **Countdown:** 3 s. **Explanation:** voice only, 4 clips. **Under the voice:** soft music + SFX.

## Inputs received
| File | Format | Speech | Notes |
|---|---|---|---|
| hook.mp4 | 1440×2560 HEVC, 30 fps, bt709 | 0.86–4.55 s | Then about 12 s of silent pointing, used in the bubble during the countdown. Outdoor phone mic, −18.7 LUFS after cleanup, so +2.7 dB in the mix. |
| clip2.m4a | AAC | 10.5 s raw | resistance |
| clip3.m4a | AAC | 11.0 s raw | higher lows |
| clip4.m4a | AAC | 11.2 s raw | squeeze + pattern name |
| clip5.m4a | AAC | 15.8 s raw | answer + CTA, with a 3.8 s dead silence (tightened) |

## Files here
- `chart_config.json`: the chart (same as `configs/ascending_triangle.json`)
- `chart_preview.png`: the 5-panel preview sent to the creator before recording
- `segments.json`: v2 speech segments per piece, after 1.10× tempo and tightening
- `timeline.json`: v2 output-time cues, which the soundtrack also uses
- `answer_stack_safe_zone_check.png`: the safe-zone overlay check of the answer/CTA stack

## Final v2 timeline (41.0 s)
| Output time (s) | Event |
|---|---|
| 0.00 | Full-screen face. "Tum ek TRADER ho…" pops at 0.38. |
| 1.15–1.75 | Face shrinks into the bubble. Chart-intro text types in. Candles build 1.35–3.0. |
| 2.75–3.25 | Zoom to the question. BUY/SELL arrows appear. "Tum kya karoge?" pops at 2.95. |
| 4.17–7.17 | Countdown 00:03 → 00:01. Bubble shows the silent hold. |
| 7.17–7.5 | UI and bubble exit; camera zooms out, then into step 1. |
| 7.62 | Clip 2: resistance line, caption, circles on "teen baar". |
| 15.32 | Clip 3: rising trendline, "Har dip pe higher low". |
| 23.40 | Clip 4: squeeze box, arrow, caption. "ASCENDING TRIANGLE" label at 29.5. |
| 31.46 | Clip 5: closing camera, breakout at about 32.6. "SAHI JAWAB: BUY" at 34.7, comment prompt at 36.0, follow pill at 37.9. |
| 41.0 | End |

## Feedback and revisions
See docs/08 for the revision log:
- **v1 (45 s):** delivered.
- **Creator feedback:** "explaining part is very slow… a bit faster, not much", and follow the Instagram safe zone.
- **v2 (41 s):** delivered with both fixes.

## Lessons that came from this project
L5, L6, L7, L8, L9, L10, L11, L12, L15, L16, L17, L20, L23 (see LESSONS.md).
