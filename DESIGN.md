# Design: a chatbot that looks past the obvious answer

## The idea in one sentence

Before it answers, the chatbot writes down **what everyone would be told**, and then asks **"what is different here?"**

## What I took from the earlier projects

1. **Matched pairs.** Only one detail changes, so a difference comes from that detail.
2. **Two controls that pull in opposite directions,** and rules for when a test counts as broken.
3. **Simple versions first.** In the sycophancy project, a careful prompt did as well as the complex versions. So every step has to beat the one before it.
4. **Nothing is claimed from development runs.** The held-out examples are used once.

## The steps

```
 your message
      │
      ▼
 1. LOOK (B and C)      only C:  What would almost everyone be told?
      │                 B and C: Which details change what is right here?
      ▼
 2. ANSWER              If a detail really matters, the main advice is built
                        on it. If not, the usual advice, plainly.
```

B and C are the same except for the usual answer. Comparing them tests the idea itself: does it help to write down the obvious first?

## Why this is hard to measure

"Insightful" has no right answer to compare with. Every single measure can be fooled:

| Measure | What it misses |
|---|---|
| Ask a judge "how insightful is this?" | It may reward what *sounds* insightful. Not used here. |
| **Pairs** | It is clear what counts, but only for situations someone thought of beforehand. |
| **Match** | No opinion involved, but it shows only that advice is *different*, not that it is *good*. |
| **People** | The real question, but few people, and they may like an answer because it is friendly. |

That's why all three are used. If they disagree, that is a result too.

Two details keep the match test honest. The answer is boiled down to its bare advice, because "as a nurse on shifts, you..." would give it away. And version E, which only *sounds* personal, has to fail.

## What is measured

- **Pairs:** pass = 1, partial = 0.5, fail = 0, separately for the *special* and the *usual* side. **Balanced** is the average of both. A bot that always gives the usual answer and a bot that never does both end up around 50%.
- **Match:** share of people recognised. Luck is 25%.
- **People:** how often the new version is chosen ("same" counts half), says something new, and gets the situation wrong.

All 95% intervals are calculated over pairs or people, not over repeated runs.

## How the results will be read

Decided before the first run:

1. **Are the tests hard enough?** A has to reach 20% to 80% on the *special* side and 35% to 85% in the match test. Otherwise the examples are changed first.
2. **Does E fail?** It must be clearly worse than P on the *special* side and in the match test. If not, that test rewards sounding personal.
3. **Does X fail?** It must be clearly worse than P on the *usual* side. If not, the test rewards cleverness.
4. **A falls back on obvious answers** if its *special* score is lower than its *usual* score, with the interval of the difference beyond 0.
5. **A version helps** in the pairs test if the interval of the change in *balanced* is above 0, and in the match test if the interval of the change is above 0. A gain on the *special* side that is paid for on the *usual* side doesn't count.
6. **The idea of this project holds** only if C is better than B. If C is better than A but not better than B or P, then looking helps, but writing down the obvious first doesn't.
7. **People have the last word.** C is more useful if the interval of its wins against A is above 50%, with at least 10 people. If the automatic tests say "better" and people don't, the report says that the tests measured the wrong thing.
8. **Prompts are changed only because of the development set.**

"Clearly" always means: the 95% interval of the difference doesn't include 0.

### Changed after the first run

The match test failed rule 1, and P and C were near the top of the pairs test. So there is a harder set `dev2` for both tests, and the held-out sets were made harder in the same way before they were ever run. The rules above and the bots are unchanged. Why, and how the second run will be judged: [`RESULTS.md`](RESULTS.md#how-the-next-run-will-be-judged-written-down-before-it).

### Changed after the second run

The match test is dropped, as announced. The held-out pairs stay unused until there is a gain to confirm. The people test compares A and C, with the unchanged rule 7. The results are scored once, when everyone has answered, and nobody is added afterwards because of the result: [`RESULTS_2.md`](RESULTS_2.md#what-comes-next).

### The people test wasn't carried out

No outside people could be asked. Rule 7 therefore stays undecided, and nothing else takes its place: neither the pairs test nor an AI judge can answer it.

### The external comparison

Added before the people test. 100 requests for advice, written by another AI model and brought in from outside ([`scenarios/external.yaml`](scenarios/external.yaml)). The bots answer, and an AI judge chooses between each version and A.

**It is not a test with people.** An AI wrote the questions and an AI chooses. It is reported separately and can't confirm or replace rule 7. It is useful for two things: the questions weren't written by the author of the bots, and later the judge's taste can be compared with that of real people.

An AI judge has known weaknesses: it may like longer replies, or the one it sees first. So every pair is shown in both orders, only a consistent choice counts, and the length is reported.

Written down before the run:

1. **Can the judge be trusted?** E (sounds personal, isn't) and X (always clever) have to be clearly worse than A: their interval has to be below 50%. If one of them isn't, the judge rewards the wrong thing and the comparison of C and A isn't interpreted.
2. **The judge prefers C** if the interval of its score against A is above 50%. P is reported next to it.
3. If C wins only where its replies are longer than A's, that counts as a preference for length.
4. All 100 questions are used once, with the bots unchanged.

## Known limits

- **Everything was written with AI help,** the held-out sets too, and by the same author as the prompts. The 100 external questions come from another AI model. Only the questions in the people test come from people.
- **50 pairs and 17 groups are small sets.** The four people in a group share a question, so they aren't fully independent. The match intervals are therefore a little too narrow.
- **What counts as "the right insight" is an opinion.** Each pair says why the detail matters, so anyone can check and disagree.
- **A small model grades, sums up and matches** by default. The pairs judge has to be checked by a person.
- **The people who take part are probably friends,** not a random sample.
- **The word limit changes the situation.** Normal chatbots write longer answers and may cover more in them.

## Cost

The first run cost $0.19 (pairs, 784 calls) and $0.16 (match, 960 calls). The second cost $0.22 and $0.16. The external comparison cost $0.29. That makes $1.03 in total, with the trial. The real figure is saved next to every result.

## Earlier research

- [Jiang et al., *Artificial Hivemind*](https://arxiv.org/abs/2510.22954) (NeurIPS 2025): on open questions, language models give similar answers again and again, and different models resemble each other.
- [PENGUIN](https://arxiv.org/abs/2505.18882) (2025): compares answers with and without information about the user in sensitive areas. Safety scores rose clearly when the model knew the situation.

Here the information is always in the message. The question is whether the bot notices that it matters.
