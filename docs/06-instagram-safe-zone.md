# 06: Instagram Reels safe zone

From the creator's size guide: the canvas is **1080 × 1920**, and Instagram's own UI covers the edges.

| Area | Keep clear | Why |
|---|---|---|
| Top | y < **220** | "Reels" title, camera icon |
| Bottom | y > **1500** (the bottom 420 px) | caption, username, audio label, nav bar |
| Sides | x < **35** and x > **1045** | rounded corners, gestures |
| Right column | x > **950** for y > **1150** | like, comment, share and save buttons |

Text, faces, the countdown, the answer and the CTA must all sit inside. Chart candles may extend past the edges, because they're background.

## Positions that passed the check (v2, 2026-12-13)
| Element | Position (centre unless noted) |
|---|---|
| Handle line | y 262 (`header_y[0]`) |
| "TRADING QUIZ" | y 352 (`header_y[1]`) |
| Timeframe tag | y 407, 26 px (above the countdown box) |
| Full-chart view before the countdown | "Pehle poora chart dekho" y 482; chart and volume profile y 545-1110 |
| Zoomed countdown view | last candle x 560; BUY / SELL x 712; volume profile x 842-976, its title and POC tag end by x 1040; chart y 490-985; question y 1046; bubble (540, 1340), R 138 |
| Step-1 caption / chart-intro lines | y 474 and 527 |
| Pattern label pill | y 492 |
| Countdown box | centre (242, 496), 274×134 |
| BUY / SELL text | left edge x 870, y 596 / 884 |
| Question "Tum kya karoge?" | y 1062 |
| Face bubble | centre (540, 1290), R 160, so it spans y 1130–1450 |
| Hook text over the full-screen face | y 1140, 76 px, ends before x 965 |
| Answer badge | y 1244 |
| "Comment karo!" line | y 1336, 35 px |
| Follow pill | y 1410 |
| Disclaimer | y 1474, 27 px |
| Closing camera | `end = (610, wy(82.5)+97, 1.0)`: prices 45–120 between y 560 and 1167 |

## The check
`SAFE_OVERLAY=1 python3 compose.py stills …` draws the safe rectangle in yellow and the button column in red. Look at every key moment, **transitions included** (LESSONS L12, L16).
