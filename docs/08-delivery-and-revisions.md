# 08: Delivery and revisions

## Delivering
- Send the MP4 with a one-line caption: length, size, and what changed.
- The reply covers three things:
  1. how the reel plays (a short timeline: hook → bubble → countdown → steps → answer/CTA)
  2. what was assumed (defaults used, timing done without word-level ASR)
  3. what to check, with an offer to change exact moments if the creator gives a timestamp
- Don't recap the build steps.

## Handling feedback
- Ask for **timestamps** ("circles too early at 0:11") whenever the feedback is about timing.
- Pace feedback: adjust `TEMPO`, `MAX_GAP` and the gaps between clips. Don't speed up the hook, because it's lip-synced video.
- Layout feedback: move positions in `compose.py` and `header_y`/`caption_y`, then check stills with the overlay before rendering.
- Version files as `_v2`, `_v3` …, and keep the previous version's inputs (`voice_v1/`, `compose_v1.py`) until the creator approves.

## Revision log, 2026-12-13 ascending triangle
| Version | Change | Reason | Length |
|---|---|---|---|
| v1 | First voice-driven build | — | 45.2 s |
| v2 | Explanation tempo 1.10×, max pause 0.55→0.40 s, clip gaps 0.25→0.15 s, countdown → first clip 0.55→0.45 s | "Explaining part is very slow, a bit faster, not much" | 41.0 s |
| v2 | Everything moved into the Instagram safe zone:<br>• header to y 262/352<br>• bubble to (540, 1290)<br>• question to y 1062<br>• answer stack to y 1244–1474<br>• closing camera framing the triangle and breakout<br>• comment line 40→35 px to clear the button column | Creator's safe-zone guide | — |

After a project, update LESSONS.md, the "Preferences already given" list in CLAUDE.md, and the project folder.
