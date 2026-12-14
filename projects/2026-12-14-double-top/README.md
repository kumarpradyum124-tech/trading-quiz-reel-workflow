# 2026-12-14: Double top quiz (voice-driven, face-cam hook, break-the-frame bubble)

## Brief
- **Pattern:** double top. **Answer:** SELL (alternates with the previous BUY reel).
- Settled preferences from CLAUDE.md applied: face-cam hook, bubble, 3 s countdown, voice-only explanation at 1.10x, soft music + SFX, safe zone, disclaimer.
- **New this time:** during the countdown the creator **breaks the frame**: head and hands come out of the circular bubble.

## Inputs received
| File | Format | Speech | Notes |
|---|---|---|---|
| hook.mov | 1440x2560 HEVC, 30 fps, bt709, 13.6 s | 0.10-3.88 s | Same beach take as 2026-12-13, already trimmed. **Jump cut at 4.133 s** (steps back), then silent pointing (used in the bubble). Audio is digital silence after 4.3 s. -18.8 LUFS after cleanup, so +2.7 dB in the mix. |
| clip2.m4a | AAC 9.7 s | 3 segments | two tops |
| clip3.m4a | AAC 9.0 s | 3 segments | neckline break |
| clip4.m4a | AAC 12.5 s | 3 segments | retest + "Isko kehte hain Double Top" |
| clip5.m4a | AAC 11.3 s | 4 segments (6 phrases at 50 ms) | answer + CTA |

No speech recognition, so phrase boundaries came from the energy profile (dips) matched to the script.

## Files here
- `chart_config.json` (= `configs/double_top.json`), `chart_preview.png`, `script.md`
- `project.json`: the per-project knobs for `compose.py` (hook timing, anchors, end view, pop-out)
- `segments.json`, `timeline.json`
- `popout_safe_zone_check.png`: the break-the-frame bubble at 00:01 with the safe-zone overlay

## v1 timeline (39.1 s)
| Output time (s) | Event |
|---|---|
| 0.00 | Full-screen face, "Tum ek TRADER ho..." pops at 0.2 |
| 0.85-1.45 | Face shrinks into the bubble, chart builds 1.05-2.5 |
| 2.47-2.97 | Zoom to the question; "Tum kya karoge?" pops at 2.85 (y 975) |
| 3.58-3.93 | Pop-out ramps in: face moves up in the bubble, head and hands break out |
| 3.93-6.93 | Countdown 00:03 -> 00:01 |
| 7.38 | Clip 2: resistance line, circles at 10.31 / 10.91 |
| 14.66 | Clip 3: neckline at 16.40, caption at 18.18 |
| 22.26 | Clip 4: retest box; "DOUBLE TOP" label at 29.09 |
| 30.24 | Clip 5: end view, breakdown at 31.89, SAHI JAWAB 33.04, comment 34.40, follow 36.74 |
| 39.13 | End (-14.2 LUFS) |

## Revision log
- 2026-12-14: chart, preview and script sent with the recording brief.
- 2026-12-14: v1 delivered (39.1 s) with the break-the-frame countdown bubble.
