# Hook and B-roll library (@tradewith_pradyum)

Every hook and B-roll you've recorded lives here, so any reel can reuse them. `catalog.json` is the index. `src/library.py` in the repo scores the clips and picks the best hook for each reel.

## Hooks (all transcribed with ElevenLabs Scribe; all beach, brown t-shirt unless noted)
| ID | Spoken line | Style | On-screen text over your face | Best for | Score | Length |
|---|---|---|---|---|---|---|
| H001 | Trader ho, is chart par buy karoge ya sell? (3 takes) | question | **TRADER** ho? | any pattern | 7.7 (take 3) | 2.4 s |
| H002 | Tum ek trader ho, aur tumhare saamne ye chart open hua hai. Tum kya karoge? (red t-shirt, 2026-12-13) | role-play | Tum ek **TRADER** ho… | any | file missing; optional now that H012 exists | 4.1 s |
| H003 | 90% traders is chart par galat side lete hain. Tum? | loss + ego | 90% **galat** hain… | reversals, traps, fakeouts | 5.0 | 3.1 s |
| H004 | Sirf teen second hai, buy ya sell. | urgency | Sirf **3 second!** | breakouts, continuation, simple patterns | **7.6** | 2.2 s |
| H005 | Pehle instinct mat suno, ye chart dhyan se dekho. | pattern interrupt | Instinct **mat suno!** | traps, fakeouts, liquidity (the obvious answer is wrong) | 7.0 | 2.5 s |
| H006 | Ye setup bahut traders ka account khaali kar deta hai. | loss / fear | Account **khaali**! | traps, reversals, liquidity | 5.5 | 2.3 s |
| H007 | Sahi jawab diya to tum top 10% trader ho. | ego challenge | **Top 10%** trader? | harder or subtle charts | 5.5 | 2.5 s |
| H008 | Ruko! Trade lene se pehle ye chart dekho. | stop the scroll | **Ruko!** | breakouts, continuation | 6.9 | 2.2 s |
| H009 | Comment mein buy ya sell likho, phir ye answer dekho. | commitment | Comment **likho!** | any (drives comments) | 6.9 | 2.6 s |
| H010 | Is chart mein ek clue chhupa hai, dhundh paoge? | curiosity | Ek **clue** chhupa hai | FVG, liquidity, divergence, anything with a hidden cue | 4.5 | 2.0 s |
| H011 | Ek candle ne poora game palat diya, tumhe pata hai kaunsi? | curiosity | **Game palat** candle | one key candle: engulfing, pin bar, sweep wick, traps | 4.4 | 2.7 s |
| H012 | Tum ek trader ho, aur tumhare saamne ye chart open hua hai, to tum kya karoge, buy ya sell? (**red t-shirt**) | role-play | Tum ek **TRADER** ho… | any; use it to break up runs of brown-shirt reels | 4.7 | 4.1 s (countdown starts at about 4 s, the latest of all hooks) |

The score measures delivery only (voice emphasis, a short line, calm gestures, a clean ending). Pattern fit matters more for retention, so the picker weighs it higher (see below).

## B-roll
| ID | What | Length | Used for |
|---|---|---|---|
| B001 | Brown t-shirt: silent hold, hands together, calm, slight smile | 9.7 s (2 windows) | Calm countdown after question, urgency, ego or loss hooks |
| B002 | Brown t-shirt: hands together, calm (a second take) | 6.0 s | Too short since the full-chart view was added (6.9 s needed) |
| B003 | **Red t-shirt**: pointing up at the chart with both index fingers, smiling | 11.5 s (2 windows) | Pairs with H012; "look at the chart" energy for "Ruko!"-style and role-play hooks. Tested on stills: the fingers stay in the circle and the head pops out cleanly |
| B004 | Brown t-shirt: thinking pose, hand on chin | 13.3 s (3 windows) | Curiosity and pattern-interrupt hooks ("clue chhupa hai", "game palat candle", "instinct mat suno"): it looks like you're working out the answer during the countdown |

B-roll audio is never used (B003 and B004 have loud background sound). The countdown is silent apart from the tick SFX.

## How each hook is placed for retention
1. **Frame 1 is your face plus the hook text.** No intro, and the text pops at 0.2 s.
2. **The chart appears on the hook's second phrase**, the moment the line points at it ("…*is chart*", "*ye chart* dhyan se dekho", "*tum* top 10%", "*trade* lene se pehle"…), never later than about 1.2 s. You shrink into the circle there, and the second phrase types in above the chart.
3. **The full chart holds for about 3 s after the hook** (timeframe, volume profile, POC; since 2026-12-25), then the question pops as the camera zooms onto the last candle. The countdown starts at about 5.7–6.6 s.
4. **The B-roll plays in the countdown circle**, for the full-chart view and the countdown, about 6.9 s in all. The picker alternates between the start and the end of each clip, and skips clips shorter than 6.9 s (B002 is 6.0 s, so it is out of rotation).
5. **The hook's promise must pay off in the reel.** "Ek candle ne game palat diya" only goes on a chart where one candle decides it, "clue chhupa hai" on a chart with a hidden cue (an FVG or a sweep), and "instinct mat suno" on a trap where the obvious answer is wrong. A hook that promises something the chart doesn't deliver loses viewers before the answer.

## How the picker chooses (`library.py pick --pattern "<pattern>"`)
- +4 when the hook's "best for" tags match the reel's pattern; −2 when the hook is specific and doesn't match
- skips the take used in the last reel; −1.5 for the same style as the last reel; −2 for each time a hook has already been used, so all of them rotate before any repeats
- plus the delivery score above
- **B-roll:** the same shirt as the hook comes first (+3), then a mood that suits the hook style (+1, e.g. the thinking pose for curiosity hooks), then the least used (−0.8 per use), and never the same B-roll twice in a row.
- It prints the take file, the B-roll and its start point, plus every `project.json` timing and text.

## Adding more
Send any hook or B-roll and it gets transcribed, split into takes, scored, tagged and added here with the next ID (H012…, B002…). The **red t-shirt** now has 1 hook and 1 B-roll; the brown has 10 hooks and 3 B-rolls. More red (or a new place) hooks would let the picker alternate looks every reel.
