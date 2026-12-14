# 2026-12-13: Recreating the reference "Trading Quiz" format (no voice)

## Brief
Rebuild the motion graphics of a reference reel (@accutraderapp "TRADING QUIZ", 22.78 s) with Claude's own tools. If the existing skills weren't enough, find and add new ones.

## What happened
1. **Research:**
   - WebFetch on Instagram failed (L1), and no browser was connected at first (L2).
   - Once Claude in Chrome was connected, the reel was broken down frame by frame with the pause-and-seek snippet (docs/01).
2. **Tools:** the existing video-making skill was enough. Rendering in Python (cairo + Pillow + OpenCV + ffmpeg) beat Remotion here, because Remotion needs a headless Chrome download that the network allowlist blocks.
3. **Build:** `src/render.py` + `src/audio.py`. Hand-designed head-and-shoulders data, five camera views, glow at quarter resolution, and synthesised music.
4. **Fixes on stills:** the boxes were too opaque (L13) and the glow tinted red candles orange (L14).
5. **Delivered** a 22.8 s, 1080×1920 MP4 with sound. The brand was the placeholder "YOUR BRAND", because the handle hadn't been asked for (L5). The original logo and music weren't copied (L4).
6. The creator asked whether it had been saved as a skill (L22). It was then packaged as the `trading-quiz-reel` skill, with configurable data, captions, brand, `zone2_side` and `timer_backing`, and tested on a bearish double-top config (L18).

## Reusable result
- `configs/example_head_and_shoulders.json`: the template recreation
- `configs/example_double_top.json`: a SELL variant
- `src/make_reel.sh <config> <out.mp4>`: a finished reel with music, no voice (22.8 s with the reference's 5 s countdown at the time; 19.8 s since the template moved to the 3 s countdown on 2026-12-14)
