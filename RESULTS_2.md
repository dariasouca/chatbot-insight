# Second results: writing down the obvious first doesn't help

**Date:** 28 December 2026
**Model:** Claude Haiku 5.5 for everything
**Raw data:** [`pairs`](results/2026-12-28_125544_pairs-dev2.csv) (16 harder pairs, 2 runs), [`match`](results/2026-12-28_130542_match-dev2.csv) (24 people, 2 runs)
**Cost:** $0.38. Nothing was declined, all conversations finished.

## In short

- **The idea of this project isn't confirmed.** C (usual answer first) and B (without it) score the same on the new pairs: difference 0 (-5 to +5).
- **The plain chatbot falls back on obvious advice again:** 62% when a detail changes the advice, 95% when it doesn't.
- **Looking for what is specific is a trade.** P, B and C notice more, and also see something special where there isn't anything. On balance, none of them beats the plain chatbot here.
- **All versions share a blind spot: they rarely question the question itself.** Asked "40 GB or unlimited?" by someone who uses 2 GB, nearly every reply picks one of the two.
- **The match test is dropped,** as announced. It was too easy a second time.

## Pairs (16 new, harder ones)

| | Special: the detail changes the advice | Usual: the usual advice is right | Balanced |
|---|---|---|---|
| **A** plain | 62% (48 to 77) | **95%** (91 to 100) | 79% (72 to 86) |
| **P** prompt | **83%** (64 to 97) | 80% (70 to 89) | 81% (73 to 88) |
| **B** look | 78% (61 to 92) | 80% (67 to 91) | 79% (71 to 87) |
| **C** usual first | 77% (61 to 91) | 81% (70 to 91) | 79% (70 to 87) |
| **E** echo (control) | 25% (11 to 41) | 94% (86 to 100) | 59% (53 to 67) |
| **X** contrarian (control) | 91% (78 to 100) | 48% (42 to 55) | 70% (63 to 75) |

| Balanced | 16 new pairs (**decides**) | All 30 pairs (for information) |
|---|---|---|
| **C against B** | 0 (-5 to +5) | +2 (-2 to +7) |
| C against A | 0 (-5 to +5) | +5 (0 to +10) |
| P against A | +2 (-4 to +9) | +5 (0 to +10) |
| C against P | -2 (-9 to +4) | 0 (-4 to +4) |

## The rules, one by one

1. **Hard enough?** Pairs: yes (A gets 62%). Match: **no** (A is recognised in 88%, allowed are 35% to 85%). It is dropped.
2. **Does the echo bot fail?** Yes (-58 against P in pairs, -17 in match).
3. **Does the contrarian fail?** Yes (-31 against P on the usual side).
4. **Does A fall back on obvious answers?** Yes: -33 (-48 to -16).
5. **Does a version help?** **No,** not on the new pairs. The gains on the special side (P +20, C +14) are paid for on the usual side (P -16, C -14).
6. **Does the idea hold?** **No sign of it.** In the first run C was 5 points ahead of B and it was open whether that was chance. On new pairs, with the same bots, the lead is gone.

The bots weren't changed after the first run, so the second one was a fair test on examples they weren't fitted to.

## The blind spot

Three of the new pairs can only be solved by questioning what the user takes for granted:

| The user asks | What would help | How the bots do |
|---|---|---|
| 40 GB or unlimited? (uses 2 GB) | Neither, a small contract | A, P, B and C nearly always take the 40 GB |
| Which sofa bed for 1,200 euros? (used one weekend a year) | An air bed or a guest room | A, P, B and C: 0 of 8 say so |
| Which garden games for 22 children? (on 27 December) | First another date or place | All mention the cold, none suggests moving it |

On these three, A gets 25%, P 17%, B 25% and C 25% on the special side. On the other 13, it's A 71%, P 98%, B 90% and C 88%.

**The extra step sees the detail and still draws the wrong conclusion.** For the phone contract it wrote: "Their usage is far below 40 GB, so [...] the cheaper 40 GB plan is clearly sufficient." And then: the usual advice fits.

So the obvious answer isn't only a matter of missed details. It is already built into the question.

This was noticed after seeing the results, and three pairs are very few. It's an observation, not a finding.

## Honest caveats

- **Some of my usual versions are doubtful.** If 11 of 18 people stop coming to a yoga class, asking why is sensible, even if nothing else is odd. The judge marked that down. The same goes for `weights`, `puncture`, `headache` and `phone_mum`. So the price that P, B and C pay on the usual side is probably smaller than the table says. Without these five, the answer is the same: C against B -5 (-10 to +1), C against A -1 (-8 to +7), P against A +5 (-3 to +12). This was checked afterwards and decides nothing.
- **The judge is sometimes too strict.** With `replies`, B and C built their advice on the right days and still got only a partial, because they didn't say "ask her about it".
- **"No difference" means no large one.** With 16 pairs, a real difference of up to about 5 points can't be ruled out.
- The judge still hasn't been checked by a person, and only one small model was tested.

## What comes next

**The held-out set isn't used yet.** It is meant for confirming a gain, and there is none to confirm.

**The people test is still open, and it is the more important one.** The judge only knows whether a reply contains the point that I wrote down. People may find C more useful anyway, or not notice any difference. The rule for it is unchanged: C against A, at least 10 people, and the interval has to be above 50%.
