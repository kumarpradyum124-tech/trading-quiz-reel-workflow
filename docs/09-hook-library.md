# Hook and B-roll library (@tradewith_pradyum)

Every hook and B-roll you've recorded lives here, so any reel can reuse them. `catalog.json` is the index. `src/library.py` in the repo scores the clips and picks the best hook for each reel.

## Hooks (all transcribed with ElevenLabs Scribe; all beach, brown t-shirt unless noted)
| ID | Spoken line | Style | On-screen text over your face | Best for | Score | Length |
|---|---|---|---|---|---|---|
| H001 | Trader ho, is chart par buy karoge ya sell? (3 takes) | question | **TRADER** ho? | any pattern | 7.7 (take 3) | 2.4 s |
| H002 | Tum ek trader ho, aur tumhare saamne ye chart open hua hai. Tum kya karoge? (red t-shirt) | role-play | Tum ek **TRADER** ho… | any | **file missing, please re-upload** | 4.1 s |
| H003 | 90% traders is chart par galat side lete hain. Tum? | loss + ego | 90% **galat** hain… | reversals, traps, fakeouts | 5.0 | 3.1 s |
| H004 | Sirf teen second hai, buy ya sell. | urgency | Sirf **3 second!** | breakouts, continuation, simple patterns | **7.6** | 2.2 s |
| H005 | Pehle instinct mat suno, ye chart dhyan se dekho. | pattern interrupt | Instinct **mat suno!** | traps, fakeouts, liquidity (the obvious answer is wrong) | 7.0 | 2.5 s |
| H006 | Ye setup bahut traders ka account khaali kar deta hai. | loss / fear | Account **khaali**! | traps, reversals, liquidity | 5.5 | 2.3 s |
| H007 | Sahi jawab diya to tum top 10% trader ho. | ego challenge | **Top 10%** trader? | harder or subtle charts | 5.5 | 2.5 s |
| H008 | Ruko! Trade lene se pehle ye chart dekho. | stop the scroll | **Ruko!** | breakouts, continuation | 6.9 | 2.2 s |
| H009 | Comment mein buy ya sell likho, phir ye answer dekho. | commitment | Comment **likho!** | any (drives comments) | 6.9 | 2.6 s |
| H010 | Is chart mein ek clue chhupa hai, dhundh paoge? | curiosity | Ek **clue** chhupa hai | FVG, liquidity, divergence, anything with a hidden cue | 4.5 | 2.0 s |
| H011 | Ek candle ne poora game palat diya, tumhe pata hai kaunsi? | curiosity | **Game palat** candle | one key candle: engulfing, pin bar, sweep wick, traps | 4.4 | 2.7 s |

The score measures delivery only (voice emphasis, a short line, calm gestures, a clean ending). Pattern fit matters more for retention, so the picker weighs it higher (see below).

## B-roll
| ID | What | Length | Used for |
|---|---|---|---|
| B001 | Beach, brown t-shirt: silent hold, hands together, calm look, slight smile | 9.7 s | The 3 s countdown circle (head pops out). It matches every hook above, since they all end with hands together. |

## How each hook is placed for retention
1. **Frame 1 is your face plus the hook text.** No intro, and the text pops at 0.2 s.
2. **The chart appears on the hook's second phrase**, the moment the line points at it ("…*is chart*", "*ye chart* dhyan se dekho", "*tum* top 10%", "*trade* lene se pehle"…), never later than about 1.2 s. You shrink into the circle there, and the second phrase types in above the chart.
3. **The question pops as the camera zooms onto the last candle**, at the end of the hook, so the countdown starts at about 2.2–3.1 s, in the window where most people decide to stay.
4. **The B-roll plays in the countdown circle**, starting where the last reel stopped (B001 now starts at 4.0 s), so the footage looks fresh.
5. **The hook's promise must pay off in the reel.** "Ek candle ne game palat diya" only goes on a chart where one candle decides it, "clue chhupa hai" on a chart with a hidden cue (an FVG or a sweep), and "instinct mat suno" on a trap where the obvious answer is wrong. A hook that promises something the chart doesn't deliver loses viewers before the answer.

## How the picker chooses (`library.py pick --pattern "<pattern>"`)
- +4 when the hook's "best for" tags match the reel's pattern; −2 when the hook is specific and doesn't match
- skips the take used in the last reel; −1.5 for the same style as the last reel; −2 for each time a hook has already been used, so all of them rotate before any repeats
- plus the delivery score above
- It prints the take file, the B-roll and its start point, plus every `project.json` timing and text.

## Adding more
Send any hook or B-roll and it gets transcribed, split into takes, scored, tagged and added here with the next ID (H012…, B002…). A **second outfit or location** would help most: right now every hook is the same beach and shirt, so back-to-back reels look alike.
