# Hook and B-roll library (@tradewith_pradyum)

Every hook and B-roll you've recorded lives here, so any reel can reuse them. `catalog.json` is the index. `src/library.py` in the repo analyses new clips and picks the best hook for the next reel.

## What's in it now
| ID | Look | Line | Takes | Status | Used in |
|---|---|---|---|---|---|
| **H001** beach-brown_trader-ho | Beach, brown t-shirt | "Trader ho, is chart par buy karoge ya sell?" (2.1 s) | 3 (take 3 best, score 7.7; take 2 5.2; take 1 5.1) | ready | 2026-12-17 Liquidity Sweep (take 3) |
| **H002** beach-red_tum-ek-trader | Beach, red t-shirt | "Tum ek trader ho, aur tumhare saamne ye chart open hua hai. Tum kya karoge?" (3.8 s) | 1 | **file missing**: please re-upload `hook.mov` | Ascending triangle, Double top, FVG, Liquidity grab |

| ID | Look | What | Length |
|---|---|---|---|
| **B001** beach-brown_hands-together | Beach, brown t-shirt | Silent hold, hands together, calm look, slight smile | 9.7 s (about 2 countdowns' worth; the next reel starts it at 4.0 s) |

## Folder layout
```text
library/
  catalog.json                     index: hooks, takes (cut points, score, V_AUR, V_Q), B-roll, every use
  hooks/H###_<look>_<line>/        original.mp4, take1.mp4 …, contact_sheet.png, notes.md
  broll/B###_<look>_<action>.mp4
```

## How a hook is chosen (automatic, `library.py pick`)
1. Each take gets a score: voice emphasis + a short line (2.6 s or less) + a calm ending pose − busy gestures.
2. The take used in the last reel is skipped, and a different look (shirt or place) from the last reel gets a bonus, so back-to-back reels don't look the same.
3. Takes used less often are preferred.
4. The B-roll with the same look goes in the countdown circle, starting where the last reel stopped.
5. It prints the `project.json` timings (chart reveal on "chart", question on "buy"/"kya").

## Adding more (send them any time)
- **Hooks:** one file per hook line; several takes in one file are fine. Keep saying the line, and hold still and quiet for about 3 s at the end.
- **B-roll:** 8–10 s silent holds in the same outfit and place as a hook (hands together, a nod, a "hmm" face). Keep your hands low, because only your head breaks the frame.
- Each new file is transcribed with ElevenLabs Scribe, split into takes, scored and added here with the next ID (H003…, B002…).
