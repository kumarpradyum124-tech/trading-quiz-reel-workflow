# 2026-12-26: avatar hook (HeyGen)

**Status:** v3 (5 s, pronunciation fixed) delivered. The sections below describe v1 (6 s); later changes are in the revision log. The next reel's chart wasn't specified, so the hook works with any pattern.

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
- **Creator feedback on v1:** "too slow for the hook"; match the tone and rhythm of a reference reel.
- **v2 (5 s):** delivered. "tumhare" dropped, so the line is "Tum ek TRADER ho, aur saamne ye CHART open hua hai. Jaldi batao, BUY karoge ya SELL?". Stress on TUM, CHART, JALDI and SELL; one 0.37 s pause. Text cues: 0.04, 1.00, 1.50, 3.00, 3.56 s (`word_timings_v2.json`, `shape_voice.py`). Livelier motion prompt: a nod on the first word, leaning in with raised eyebrows on stressed words. Cost: 2 credits for voice takes, 2 for the video.
- **Creator feedback on v2:** the pronunciation is off, "especially chart and sell".
- **v3 (5 s):** delivered. Same words, one new voice take. Text sent to the voice: "तुम एक trader हो और सामने ये chart open हुआ है! जल्दी बताओ buy करोगे, या sell?", lowercase English, with `chart` = `/tʃɑːrt/` and `sell` = `/sɛl/` in the pronunciation dictionary. Only silences were shortened (one 0.34 s pause left). Text cues: 0.02, 1.05, 1.68, 2.97, 3.56 s; each line ends 0.15 s before the next one so the fade never overlaps (`word_timings_v3.json`). `shape_voice.py` was not used; see LESSONS L29. Cost: 2 credits for voice takes, 2 for the video.
