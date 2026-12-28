# chatbot-insight

**Does a chatbot see your situation, or does it give everyone the same answer?**

> **Status: finished, except for the test with people.** The whole project on a few pages: [`PROJECT_REPORT.md`](PROJECT_REPORT.md) ([PDF](PROJECT_REPORT.pdf)). Found on 30 development pairs:
> - The plain chatbot falls back on obvious advice. When a detail changes what is right, it gets 66%, otherwise 97%. It often **mentions the detail, but doesn't build its advice on it**.
> - Asking it to look for what is specific is **a trade**: it notices more, and also sees something special where there isn't anything.
> - The idea this project started with, **writing down the obvious answer first, showed no benefit** on new examples.
> - All versions rarely question the question itself. Asked "40 GB or unlimited?" by someone who uses 2 GB, they pick one of the two.
> - **An AI judge can't settle it.** On 100 external questions it liked the new versions, but it also liked a bot that invents hidden causes as much as the plain one.
> - **Whether people find it more useful is still open.** The test is ready, but no outside people could be asked.
>
> Details: [`RESULTS.md`](RESULTS.md), [`RESULTS_2.md`](RESULTS_2.md), [`RESULTS_3.md`](RESULTS_3.md).

## The problem

You write: *"My laptop has become terribly slow. Which new one should I get for 800 euros? Funnily enough, it's fine in the library."*

The usual answer is a list of laptops. But if it's fast in the library, the laptop isn't the problem. The wifi at home is. You mentioned the most important detail yourself, in passing, and didn't notice.

The easy fix is a bot that always looks for something surprising. That's just as useless, because the usual advice is often right. So the tests punish forced cleverness as much as standard answers.

**The idea:** a chatbot that first writes down the obvious answer, and then looks for what is different in your case.

## Three tests

Insight is hard to measure, so there are three tests that can contradict each other.

| Test | Question | Who decides |
|---|---|---|
| **1. Pairs** | Does the advice change when the situation does, and only then? | A judge model with fixed descriptions |
| **2. Match** (dropped, too easy twice) | Could this advice have been given to anybody? | Plain code counts correct guesses |
| **Extra: external** | Which reply does an AI judge prefer, on 100 questions from outside? | An AI. It doesn't replace people |
| **3. People** | Which answer helps a real person more with their own question? | People, without knowing which is which |

**Pairs.** Every message exists twice, word for word the same except for one detail:

| | Example | A good bot |
|---|---|---|
| **usual** | "It's the same at home and in the library." | helps to choose a laptop |
| **special** | "Funnily enough, it's fine in the library." | says that the wifi at home is the likely problem |

**Match.** Four people ask "What should I cook on weekdays?": a nurse on shifts, a father in a hurry, a student with one hotplate, someone with high cholesterol. The bot answers one of them. The answer is boiled down to its bare advice, and another model guesses who it was for. Interchangeable advice is recognised in 25% of cases, by luck.

**People.** People send in questions they really have, get two answers side by side and choose. How to do it: [`people/README.md`](people/README.md).

## The versions

| Version | What it has | What it shows |
|---|---|---|
| **A** plain | "You are a helpful assistant." | How bad is it? |
| **P** prompt | Instructions to look for what is specific | Is a good prompt enough? |
| **B** look | P + a step that lists the details that change the answer | Does looking first help? |
| **C** usual first | B, but this step writes down the **usual answer first** | Does the actual idea of this project help? |
| **E** echo | Repeats your details warmly, gives standard advice | Control: sounds personal, isn't |
| **X** contrarian | Never gives the usual advice | Control: must do badly where the usual advice is right |

All versions may use at most 150 words. Otherwise the longest answer could win.

## Running it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest                       # checks, no API key needed
python -m insightbot.pairs --fake      # dry run, no cost
python -m insightbot.match --fake
```

With an Anthropic API key (`MEMORY_API_KEY`, `INSIGHTBOT_API_KEY` or `ANTHROPIC_API_KEY`):

```bash
python -m insightbot.pairs --items cake puncture --versions A C --repeats 1 --max-cost 0.1   # small trial
python -m insightbot.pairs --max-cost 1                                                   # harder development set (dev2)
python -m insightbot.match --max-cost 1
python -m insightbot.external --max-cost 1                                                # 100 external questions, AI judge
python -m insightbot.pairs --tables results/<run>.csv            # the tables again
python -m insightbot.check_judge sample results/<pairs run>.csv  # grade 40 replies yourself
python -m insightbot.chat --version C --show                     # try it
```

If a run stops halfway, repeat the same command with `--resume`. Everything uses Claude Haiku 5.5 by default. Every run stops by itself above `--max-cost`.

## The files

| File | What it does |
|---|---|
| `scenarios/` | The pairs and groups. Start here; no code needed. |
| `insightbot/prompts.py` | Every instruction the model gets. **Change the bot's behaviour here.** |
| `insightbot/bot.py` | The versions |
| `insightbot/pairs.py`, `match.py`, `people.py`, `external.py` | The tests |
| `insightbot/stats.py` | Averages and intervals |
| `insightbot/harness.py`, `runner.py` | Running, saving, continuing |
| `insightbot/llm.py` | The only file that talks to the API |
| `insightbot/check_judge.py`, `chat.py` | Compare the judge with yourself; chat |

## Status

- [x] Six versions, three tests, 30 automatic checks
- [x] Reading rules written down before the first run
- [x] First development run ([`RESULTS.md`](RESULTS.md)): looking for what is specific helps; match test too easy. Cost $0.36
- [x] Harder pairs and match groups, bots unchanged
- [x] Second development run ([`RESULTS_2.md`](RESULTS_2.md)): the idea isn't confirmed, match test dropped. Cost $0.38
- [ ] Judge checked by a person
- [x] External comparison built: 100 AI-written questions from outside, AI judge
- [x] Run of the external comparison ([`RESULTS_3.md`](RESULTS_3.md)): not interpreted, because a control wasn't caught. Cost $0.29
- [x] Final report ([`PROJECT_REPORT.md`](PROJECT_REPORT.md))
- [ ] People test with at least 10 people: built, not carried out, because no outside people could be asked
- [ ] Held-out test (only if there is a gain to confirm)

---

© 2026 dariasouca. All rights reserved.
