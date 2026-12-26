# 2026-12-26: 5-second avatar hook (HeyGen)

**Status:** voice done; video not rendered yet, because the HeyGen API wallet was empty (LESSONS L24).

## Brief
A 5 s hook for the next quiz reel, spoken by the "Pradum Kumar" avatar. The next reel's chart wasn't specified, so the hook works with any pattern.

## Script
- **On screen (Hinglish):** "Tum ek TRADER ho…" → "aur saamne ye chart open hua hai." → "BUY karoge ya SELL?"
- **Sent to the voice:** "तुम एक trader हो, और सामने ये chart open हुआ है। Buy करोगे या sell?"
- **Timing:** `word_timings.json`, in seconds from the start of the 4.96 s voice track. The chart reveal is on "chart" (2.17 s) and the question starts at 3.49 s.

## Render settings
Look "Pradum Kumar" (the photo look, the sharpest of the four), Avatar 6 Turbo, 1080p, 9:16, fit `cover`, with the voice track as audio.

Motion prompt: "Looks straight into the camera with confident, energetic eye contact. Raises eyebrows slightly on the question at the end. Small natural head movements, then holds a questioning look."

## Still needed for the full reel
About 4 s of silent hold for the face bubble during the countdown (LESSONS L8).
