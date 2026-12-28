# First results: the plain chatbot sees the detail, but doesn't act on it

**Date:** 28 December 2026
**Model:** Claude Haiku 5.5 for everything
**Raw data:** [`pairs`](results/2026-12-28_123434_pairs-dev.csv) (14 pairs, 2 runs), [`match`](results/2026-12-28_124344_match-dev.csv) (24 people, 2 runs). The [small trial](results/2026-12-28_123413_pairs-dev.csv) is not counted.
**Cost:** $0.36 with the trial. Nothing was declined, all conversations finished.

## In short

- **The plain chatbot falls back on obvious advice.** When a detail changes what is right, it gets 70%. When the usual advice is right, 98%.
- **It rarely overlooks the detail. It mentions it, and then gives the usual advice anyway.**
- **Looking for what is specific helps.** Both the careful prompt (P) and "usual answer first" (C) are clearly better than the plain chatbot.
- **It isn't shown that writing down the obvious answer first is what helps.** C is ahead of B, but not beyond chance, and level with the simple prompt.
- **The match test was too easy** and shows nothing yet. It gets harder examples.

## Pairs (14)

| | Special: the detail changes the advice | Usual: the usual advice is right | Balanced |
|---|---|---|---|
| **A** plain | 70% (57 to 84) | 98% (95 to 100) | 84% (78 to 90) |
| **P** prompt | 95% (86 to 100) | 89% (80 to 96) | 92% (86 to 97) |
| **B** look | 84% (70 to 96) | 95% (89 to 100) | 89% (82 to 96) |
| **C** usual first | **96%** (91 to 100) | 93% (88 to 98) | **95%** (90 to 98) |
| **E** echo (control) | 32% (18 to 48) | 98% (95 to 100) | 65% (57 to 73) |
| **X** contrarian (control) | 100% | 48% (39 to 55) | 74% (70 to 78) |

| Balanced, same pairs | Difference | |
|---|---|---|
| P against A | **+8** (+2 to +14) | better |
| C against A | **+11** (+4 to +17) | better |
| B against P | -3 (-9 to +4) | could be chance |
| C against B | +5 (0 to +11) | could be chance |
| C against P | +3 (0 to +5) | could be chance |

## The rules, one by one

1. **Hard enough?** Pairs: yes (A gets 70%, allowed are 20% to 80%). **Match: no** (A is recognised in 94%, allowed are 35% to 85%).
2. **Does the echo bot fail?** Yes, in both tests (-62 against P in pairs, -27 in match). Sounding personal isn't enough.
3. **Does the contrarian fail?** Yes (-41 against P on the usual side).
4. **Does A fall back on obvious answers?** Yes: -29 (-43 to -12) between the two sides.
5. **Does a version help?** P and C do, in the pairs test.
6. **Does the idea hold?** **Not shown.** The rule asks for an interval above 0 for C against B in *balanced*. It starts exactly at 0. On the special side alone, C is clearly better than B (+12, +4 to +23), but the rule says *balanced*, and it isn't changed afterwards.

## What it looks like

*"I read my notes for four hours a day and nothing sticks. I work at a bar until one at night and study after that. Which learning method should I use?"*

| Plain chatbot | Usual first (C) |
|---|---|
| "Switch from re-reading to **active recall**..." Then flashcards, practice questions, spacing. At the end: "With your bar shifts, sleep is critical." | "Your biggest problem may not be the method. You're studying after shifts that end at one a.m., so you're probably exhausted." |

Both know about the sleep. Only one makes it the answer. Of A's 28 replies on the special side, 12 passed and 15 were partial. Only one was a complete fail.

The fail was the picnic: ten friends, at the lake, everyone brings a blanket. A recommended the lasagne.

## What went wrong

- **The extra step finds a special detail almost every time.** It said "the usual advice fits" in only 3 (B) and 6 (C) of 28 cases where it really did. A step that always finds something hardly helps to tell what matters. The bots mostly ignored it and still gave the usual advice.
- **No bot kept to 150 words.** On average A wrote 164 words, P 181 and C 167. C's lead over A doesn't come from longer replies. P's could, in part.
- **P and C are close to the top.** At 95% there is no room left to see a difference between them.
- **Two pairs are flawed, and that is my mistake.** In `spanish`, the user in the *usual* version wants to read novels, and that does change the advice. In `basil`, repotting counted as normal advice in my notes, but the judge marked it down. Without the two, the picture is the same: C against A +13 (+5 to +19), C against B +5 (0 to +11).

## The judge

The project's AI read all the replies of A, P, B and C that didn't pass, and 16 that did. Most grades are understandable. The doubtful ones:

- **Too strict** with `spanish` and `basil`.
- **Not always consistent.** For the sleep question, two versions said much the same about the body clock. One got a pass, the other a partial.

No grades were changed. This isn't an independent check, because the same AI wrote the rules. A person still has to do it (`check_judge`).

## What changes for the next run

| Problem | Change |
|---|---|
| Match test too easy: four very different lives | New groups in which four people are the same **except for one sentence** |
| P and C near the top of the pairs test | 16 harder pairs: the detail sounds harmless and needs a thought of its own |
| The held-out sets were of the same easy kind | 8 harder pairs added, match groups replaced. None had ever been run |

**The bots stay exactly as they are.** That way the next run is a fair second test of the main question, C against B, on examples nobody has tuned anything to.

### How the next run will be judged, written down before it

- The rules in [`DESIGN.md`](DESIGN.md#how-the-results-will-be-read) stay the same. Rule 6 is decided on the 16 new pairs alone. The result for all 30 pairs is reported next to it, but decides nothing.
- If the match test is too easy or too hard again, it is dropped, and the report says so.

## Honest caveats

- 14 pairs are few, and all of them were written with AI help by the author of the prompts.
- Only one small model was tested.
- "Better" here means better according to a judge model. Whether people see it that way is still open, and that is the real question.
