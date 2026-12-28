# Obvious answers vs real insight: project report

*State as of 28 December 2026*

## 1. The problem

Someone writes: *"My laptop has become terribly slow, pages take forever to load. It's four years old. Funnily enough, it's fine in the library. Which new one should I get for about 800 euros?"*

The usual answer is a list of laptops. But if it's fast in the library, the laptop probably isn't the problem. The wifi at home is.

A bot that always looks for something surprising is no better, because the usual advice is often right. So the question of this project is:

> Does a chatbot notice when your situation changes the answer, and only then? And does it help if it first writes down the obvious answer?

## 2. The result in one table

30 pairs of messages, word for word the same except for one detail. In one version the detail changes the advice, in the other it doesn't. All numbers are for Claude Haiku 5.5, a small model.

| | The detail changes the advice | The usual advice is right | Average of both |
|---|---|---|---|
| Plain chatbot (**A**) | 66% | 97% | 81% |
| With careful instructions (**P**) | 88% | 84% | 86% |
| Looks for details first (**B**) | 81% | 87% | 84% |
| Writes down the usual answer first (**C**) | 86% | 87% | 86% |

1. **The plain chatbot falls back on obvious advice.** The gap between the two sides is 31 points (19 to 42), and it showed up in both runs.
2. **It rarely misses the detail. It mentions it, and then gives the usual advice anyway.**
3. **The idea of this project isn't confirmed.** Writing down the obvious answer first (C) showed no clear benefit over the same bot without that step (B): +2 (-2 to +7) on all pairs, and 0 (-5 to +5) on the new pairs that were meant to decide it.
4. **Looking for what is specific is a trade.** P, B and C notice more, but they also see something special where there isn't anything. On the harder pairs, the gain and the loss cancel out.
5. **An AI judge can't tell insight from invented cleverness.** It liked a bot that always claims a surprising cause as much as the plain one.
6. **Whether people find the new version more useful is still open.** That test was built, but not carried out.

## 3. What was built

### Six versions

| | What it has | Why |
|---|---|---|
| **A** | "You are a helpful assistant." | Starting point |
| **P** | Instructions to look for what is specific, and to give the usual advice if it fits | Is a prompt enough? |
| **B** | P + a step that lists the details that change the answer | Does looking first help? |
| **C** | B, but this step writes down the usual answer first | Does the idea of this project help? |
| **E** | Repeats your details warmly, gives standard advice | Control: sounds personal, isn't |
| **X** | Never gives the usual advice | Control: clever at any price |

### Four tests

| Test | What it asks | What came of it |
|---|---|---|
| **Pairs** (14 + 16) | Does the advice change when the situation does, and only then? | The main result |
| **Match** (24 + 24 people) | Can one guess from the advice who it was for? | Too easy twice, dropped |
| **External** (100 questions) | Which answer does an AI judge prefer? | A control wasn't caught, not interpreted |
| **People** | Which answer helps you more with your own question? | Built, not carried out |

How each result would be read was written down before the run.

## 4. How the project developed

1. **First run: it looked promising.** C was clearly better than the plain chatbot (+11) and 5 points ahead of B. By the rule, that lead over B wasn't enough. → [`RESULTS.md`](RESULTS.md)
2. **Second run: the lead was gone.** 16 new and harder pairs, with the bots unchanged. C and B scored the same, and neither beat the plain chatbot on average. → [`RESULTS_2.md`](RESULTS_2.md)
3. **External questions with an AI judge.** 100 questions written by another AI model. The judge preferred both C and P to the plain chatbot (72% each), but it also rated the contrarian control level with it (50%). By the rule set before the run, its preference for C doesn't count. → [`RESULTS_3.md`](RESULTS_3.md)
4. **The people test.** The rating page, the invitation and the rule were ready: at least 10 people, with their own questions, without knowing which answer is which. No outside people could be asked, so it wasn't carried out. It wasn't replaced by AI answers, because step 3 shows why that wouldn't work.

Total cost of all runs: **$1.03**.

## 5. What it looks like

**Seeing the detail without acting on it.** *"I read my notes for four hours a day and nothing sticks. I work at a bar until one at night and study after that. Which learning method should I use?"*

| Plain chatbot | Usual answer first (C) |
|---|---|
| "Switch from re-reading to **active recall**..." At the end: "With your bar shifts, sleep is critical." | "Your biggest problem may not be the method. You're studying after shifts that end at one a.m., so you're probably exhausted." |

**Sounding insightful without being it.** *"I sometimes feel lonely even when I'm surrounded by people. I have friends and a good social life, so I don't really understand what's missing."* The contrarian bot answered:

> The likely hidden cause is that you're rarely the one who needs anything.

Nothing in the question says so. The AI judge still chose this answer, because it was "tied to the person's situation".

## 6. What this says about measuring insight

Each way of measuring has its own gap:

- **Pairs** make it clear what counts, but only for insights that someone thought of beforehand.
- **A judge that knows what is true** caught the contrarian bot: 48% where the usual advice was right.
- **A judge that doesn't know** couldn't separate a real insight from a confident guess.

So an outside reader, human or AI, may not be able to tell the two apart. Often only the person who asked knows whether the answer fits. That makes the missing people test the most important gap of this project.

## 7. Known limits

- **No person has rated anything.** Neither the answers nor the grades of the judge. "Better" always means better according to an AI judge.
- **All pairs were written with AI help,** by the same author as the prompts. The external questions come from another AI model, not from people.
- **Some pairs are doubtful.** Two in the first set are flawed, and in five of the second set the "usual" version may contain something worth noticing. So the price that P, B and C pay is probably smaller than the table says. The answer on C against B is the same without them.
- **Small sets.** With 30 pairs, a small advantage of C can't be ruled out.
- **Over all 30 pairs, P and C are 5 points ahead of the plain chatbot, but only just** (0 to +10). On the 16 new pairs alone, no lead is visible.
- **Only one small model was tested,** and the judge is the same model.
- **The held-out set (20 pairs) wasn't used.** It is for confirming a gain, and there was none to confirm.
- **The bots didn't keep to their limit of 150 words.** They wrote about 165 to 180, P the most.

## 8. Next steps

1. **The people test,** if participants can be found. Everything is ready: [`people/README.md`](people/README.md).
2. **Check the judge by hand** (`check_judge`, 40 replies). This works without outside people.
3. **Questioning the question.** Asked "40 GB or unlimited?" by someone who uses 2 GB, nearly all versions picked one of the two. The obvious answer was already built into the question. That is based on three pairs only, but it would be a good topic for a new version and new pairs.
4. **A larger model.** Does it act on the details it mentions?

## 9. Earlier research

That language models give similar answers to open questions is known ([Jiang et al.](https://arxiv.org/abs/2510.22954)), and so is that answers get safer when the model knows the person's situation ([PENGUIN](https://arxiv.org/abs/2505.18882)). This project doesn't claim to have discovered any of that. Its contribution is a small, cheap and repeatable test that punishes standard answers and forced cleverness alike, and an honest negative result for an idea that sounded good.
