# Recorded hook + B-roll on file (beach, brown t-shirt, 2026-12-17)

These clips are kept so we can reuse them in future reels. The line is pattern-neutral: **"Trader ho, is chart par buy karoge ya sell?"** It works for any BUY or SELL quiz. The words come from an ElevenLabs Scribe transcription.

## Files
| File | What it is | Length |
|---|---|---|
| `hook_trader-ho_beach_2026-12-17_3takes.mp4` | The original upload (1440×2560 HEVC, 30 fps): 3 takes, then a 1.5 s silent hold | 8.8 s |
| `hook_trader-ho_beach_take1_trimmed.mp4` | Take 1, ready to use | 2.35 s |
| `hook_trader-ho_beach_take2_trimmed.mp4` | Take 2, ready to use | 2.35 s |
| `hook_trader-ho_beach_take3_trimmed.mp4` | Take 3, used in the 2026-12-17 Liquidity Sweep reel | 2.4 s |
| `broll_hands-together_beach_2026-12-17.mp4` | Silent B-roll: hands together, a calm look, a slight smile, the same spot and shirt | 9.7 s |
| `contact_sheet_takes_and_broll.png` | Stills of each take (top row) and of the B-roll (bottom row) | |

## The three takes compared
| | Take 1 | Take 2 | Take 3 |
|---|---|---|---|
| Source cut points | 0.00–2.30 s | 2.33–4.83 s | 4.87–7.30 s (+ hold to 8.8) |
| Speech | 0.10–2.28 | 2.70–4.76 | 5.12–7.22 |
| Gestures | Hands together, then a **finger raised on "is chart"** and an open hand | **Open palms**, then a finger raised on "buy karoge" | Hands together, **finger raised on "chart"**, then back to hands together |
| Voice | Even, the least emphasis | Medium emphasis | **The most emphasis** (widest loudness swing) |
| Body motion | The most (busy) | Medium | The least (cleanest crop for the bubble) |
| Ending pose | Hand mid-gesture | Hands low, moving | **Hands together**, which matches the B-roll exactly |
| Loudness | −12.7 LUFS | −12.3 LUFS | −12.7 LUFS |

**Ranking:** take 3 is the best default. It has the strongest delivery and the calmest framing, and it cuts invisibly into the B-roll because the pose is the same. Take 2 is the alternate: its different gestures make a back-to-back reel look less repeated. Take 1 is a backup; its gestures are busy for the circle crop.

## Where to place them in a reel
| Moment | Clip | Settings (`project.json`, times inside the trimmed take) |
|---|---|---|
| 0 – ~0.85 s, full-screen face | the chosen take | `HOOK_T0` 0.0, `T_HOOKTXT` 0.2, `hook_text` "*TRADER* ho?" |
| ~0.85 s, chart reveal and shrink to the bubble | same take, on "is **chart**" (the finger points up here in takes 1 and 3) | `V_AUR` 0.85 (take 1: 0.85, take 2: 0.9, take 3: 0.85), `chart_lines` ["Is chart pe…"] |
| ~1.4–2.3 s, the question | same take, "buy karoge ya sell?" | `ZOOM_Q` 1.85, `BUILD_SPAN` 1.0, `T_QTEXT` 2.15, `question_text` "*BUY* karoge ya ~SELL?~" |
| 2.4–5.4 s, the 3 s countdown in the circle, head breaks the frame | **B-roll 0.0–3.4 s** | join it after the take in `in/hook.mp4`, `HOOK_CUTS` [take length], `CUTS=` the same (LESSONS L39) |

The countdown then starts at about 2.4 s, which is within the hook-library target of "countdown by about 3 s".

## Getting more out of the B-roll
- The countdown and the full-chart view use about 6.9 s of its 9.7 s (since 2026-12-25). For the next reel, start the B-roll at **2.8 s** (`-ss 2.8` when joining), so the circle doesn't show the exact same frames twice in a row.
- The calm smiling hold would also suit an **end-card bubble** beside "Comment karo! / FOLLOW". compose.py doesn't support that yet; it's a small addition if you want it.

## Rotation advice
- Don't use the same take in two reels back to back: same beach, same shirt, same line. Alternate take 3 and take 2, and mix in other hooks from `hooks/hook-library.md` (a different shirt and location).
- Log which take each reel used in its project README, so Instagram retention can be compared per take.
