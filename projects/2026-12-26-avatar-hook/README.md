# 2026-12-26: 6-second avatar hook (HeyGen)

**Status:** v1 delivered. The next reel's chart wasn't specified, so the hook works with any pattern.

## Script
- **On screen (Hinglish):** "Tum ek TRADER ho…" → "Aur tumhare saamne / ye CHART open hua hai" → "Jaldi batao… / BUY karoge ya SELL?"
- **Sent to the voice:** "तुम एक trader हो, और तुम्हारे सामने ये chart open हुआ है। जल्दी बताओ, buy करोगे या sell?"

## Timeline (6.0 s, seconds from the start; `word_timings.json` has every word)
| Time | Event |
|---|---|
| 0.05 | "Tum ek TRADER ho…" |
| 1.20 | "Aur tumhare saamne" |
| 2.24 | "ye CHART open hua hai" (the word "chart" is at 2.46: the chart-reveal cue) |
| 3.85 | "Jaldi batao…" |
| 4.78 | "BUY karoge ya SELL?" |

## Render settings
Look "Pradum Kumar" (the photo look, the sharpest of the four), Avatar 6 Turbo, 1080p, 9:16, fit `cover`, lip-synced to the voice track. HeyGen returns 25 fps; the delivered file is 30 fps at −14 LUFS. Cost: 2 plan credits.

Motion prompt: "Looks straight into the camera with confident, energetic eye contact. Small natural head movements. Raises eyebrows slightly on the question at the end, then holds a questioning look."

## Still needed for the full reel
About 4 s of silent hold for the face bubble during the countdown (LESSONS L8).

## Revision log
- **5 s version:** voice made, never rendered (LESSONS L24).
- **v1 (6 s):** delivered.
