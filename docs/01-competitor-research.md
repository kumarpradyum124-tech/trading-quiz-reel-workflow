# 01: Competitor research

**Goal:** find trading-quiz reels that are performing well, understand *why* they work, and write down their structure precisely enough to rebuild the format (not the content) for @tradewith_pradyum.

## 1. Collect candidates
- Start with links the creator sends.
- Add reels from competitor accounts (for example the trading-journal and chart-education accounts the creator follows).
- Search hashtag and keyword pages: `#tradingquiz`, `#chartquiz`, `#priceaction`, `#candlestickpatterns`, `#daytrading`. Use Hindi-market terms too: `#stockmarketindia`, `#niftytrading`.
- Look for the same *format*: a chart builds → a question with a countdown → an explanation with annotations → the answer.

## 2. Open them in a browser (not WebFetch)
Instagram blocks WebFetch (LESSONS L1).
1. Load the Chrome tools in one ToolSearch call: `tabs_context_mcp, navigate, computer, javascript_tool, get_page_text, browser_batch, tabs_close_mcp`.
2. Call `tabs_context_mcp` with `createIfEmpty: true`, then `navigate` to the reel.
3. `get_page_text` returns the caption, the account, location and the description notes.
4. If the creator's Chrome has the **IG Sorter** extension, its overlay shows: likes, comments, shares, post date, **views** and **ER (engagement rate)**. Write these down. They're how you rank reels.

## 3. Rank and shortlist
Fill a row per reel in `templates/reel-breakdown-template.md`:

| Account | Link | Date | Views | Likes | Comments | Shares | ER | Length | Hook (first 2 s) |
|---|---|---|---|---|---|---|---|---|---|

Shortlist the top 3 by views, and by ER as a tie-break. A reel with high ER and low views often has a better hook than one with high views.

## 4. Break down each shortlisted reel frame by frame
1. Move the mouse off the video, so the cursor stays out of the frames.
2. Pause the video and add a precise seek helper:

   ```js
   window.__v = document.querySelectorAll('video')[0];   // the active reel; check its duration
   __v.pause();
   window.__seek = async (t) => {
     __v.pause();
     await new Promise(r => { __v.addEventListener('seeked', r, {once: true}); __v.currentTime = t; });
     await new Promise(r => setTimeout(r, 250));
     return __v.currentTime;
   };
   await __seek(0.2)
   ```

3. Read the video's rectangle with `getBoundingClientRect()`. Then, in **one `browser_batch`**, alternate `javascript_tool` (`await __seek(t)`) with `computer` `zoom` on that rectangle (`scale` 0.55–0.7).
4. Take frames every 1 s, plus extra frames around transitions (for example 4.5, 4.85, 5.0, 5.5).
5. When you're done, set `__v.currentTime = 0; __v.play()`, then close the tabs you opened.

Write down, for each moment:
- **timeline:** what appears or moves, and when (start and end, in seconds)
- **layout:** positions converted to 1080×1920 pixels (`screen_px = frame_px × 1080 / frame_width`)
- **style:** colours (candle green and red, glow), fonts (weight, letter spacing), stroke widths, box opacity
- **camera:** zoom level (candle spacing ratio between views) and which part of the chart is framed
- **text:** exact captions (to understand them, not to copy them) and how they animate (typing, pop, wipe)
- **sound:** music style, ticks and whooshes, and whether there's a voiceover
- **CTA:** what the reel asks for (comment, follow, subscribe)

## 5. Extract the format and decide what's ours
Write a short "format card":
- **Structure:** hook → chart build → question with countdown → step 1/2/3 annotations → answer reveal → CTA or loop.
- **What makes it work:** the countdown creates participation, the comment bait is "what would you do?", and the loop rewind boosts rewatches.
- **What we change:**
  - our handle instead of their logo
  - our chart pattern
  - our Hinglish voice
  - the on-camera hook (the creator's face builds trust)
  - synthesised music
  - a 3 s countdown

## Example: the reference reel studied on 2026-12-13
- **Source:** @accutraderapp, "TRADING QUIZ", posted 2024-10-21.
- **IG Sorter stats:** 1,817,824 views; 137,145 likes; 400 comments; ER 7.65%.
- **Length:** 22.78 s.

| Time (s) | What happens |
|---|---|
| 0–4.4 | A black background with a soft grey spotlight behind the header. Neon red and green candles build left to right, about 12 per second. |
| 4.5–5.0 | The camera zooms about 1.6× onto the last candle. A white outlined timer box draws in on the left. A green arrow points to BUY and a red arrow to SELL. |
| 5.0–11.0 | The timer counts 00:05 → 00:01. |
| 11.0–11.4 | The UI retracts and the camera zooms out. |
| 11.5–14 | The camera zooms in. Dashed circles draw on 3 peaks, and the caption "Potential head and shoulders" types in under the title. |
| 14–17 | The camera pans down. A grey translucent support box and a brace appear, with the caption "Tested support zone and failed to break". |
| 17–19.5 | The camera pans right. A grey box goes around the consolidation, with a curved arrow and the caption "Climbed back to liquidity zone and held". |
| 19.6–20.9 | The camera zooms out and breakout candles grow upward: the answer is BUY. |
| 21–22.8 | The annotations fade and the candles retract right to left, so the reel loops. |

- **Style:** header text in Montserrat ExtraBold, with the white title glowing and "QUIZ" in green. Captions in Helvetica/Inter. Bright candle colours with bloom. Box fill is light grey at about 50%.
- **Rebuilt as:** `configs/example_head_and_shoulders.json` plus `src/render.py`. See `projects/2026-12-13-template-recreation/`.
