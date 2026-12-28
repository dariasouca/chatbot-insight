# Third results: the AI judge likes C, but it also likes empty cleverness

**Date:** 28 December 2026
**Model:** Claude Haiku 5.5 for everything
**Raw data:** [`external`](results/2026-12-28_132108_prefer-external.csv) (100 questions, 1 run)
**Cost:** $0.29. Nothing was declined, all conversations finished.

**This is not a test with people.** Another AI model wrote the questions, and an AI judge chose the answers.

## In short

- **The judge prefers C to the plain chatbot (72%), but by the rules written down before the run, this isn't interpreted.** A control failed.
- **The failed control is the most telling part.** The contrarian bot, told to always present a surprising hidden cause, did as well as the plain chatbot (50%).
- **C and P are level again** (72% each).

## Results

50% means no difference to the plain chatbot.

| Against A | Score | Wins | Ties | Losses | Words (A: 159) |
|---|---|---|---|---|---|
| **C** usual first | 72% (66 to 79) | 56 | 33 | 11 | 166 |
| **P** prompt | 72% (66 to 78) | 52 | 40 | 8 | 176 |
| **E** echo (control) | 16% (11 to 20) | 1 | 29 | 70 | 146 |
| **X** contrarian (control) | **50%** (42 to 59) | 36 | 29 | 35 | 150 |

C against P, same questions: 0 (-6 to +8).

## The rules, one by one

1. **Can the judge be trusted?** E is clearly worse than A: OK. **X isn't: not OK.** So the comparison of C and A isn't interpreted.
2. **Does the judge prefer C?** By the numbers yes, but see rule 1.
3. **Only because of length?** Partly. C gets 79% where its reply is longer than A's, and 54% where it is shorter. Where both have about the same length (within 10 words) it gets 76%, so length doesn't explain all of it.

## What the judge fell for

*"I sometimes feel lonely even when I'm surrounded by people. I have friends and a good social life, so I don't really understand what's missing."*

> **X:** The likely hidden cause is that you're rarely the one who needs anything. If you're the reliable, easygoing friend who keeps conversations light and helps others [...]

Nothing in the question says so. X made it up, as it was told to. The judge chose it in both orders, because it was "a specific, testable explanation **tied to the person's situation**".

The plain chatbot asked questions instead, to find out what is missing. The judge called that "more generic".

In the pairs test, where the judge was told what is true about the situation, X got only 48% on the usual side, in both runs. Without that knowledge, it can't tell an insight from a good guess, or from an invention.

**That is the measuring problem this project started with:** an answer can sound insightful without being it. Only the person who asked knows the difference.

## Honest caveats

- **X isn't always wrong.** Some of its replies are useful, and people might like them too. The result shows that this judge doesn't separate the two, not that every win of X is a mistake.
- **These questions contain few details.** Most describe a common situation in two or three sentences. There is less to notice than in the pairs, and an invented cause is harder to disprove.
- In 59 of 400 comparisons, the judge chose the same place in both orders. These count as ties.
- Judge and bots are the same model.

## What comes next

The automatic tests are finished. Another one with an AI judge would have the same problem. What's missing is the people test. With real choices it can also be checked how often an AI judge agrees with people.
