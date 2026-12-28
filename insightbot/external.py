"""The external test: which reply does an AI judge prefer, on 100 questions from outside?

    python -m insightbot.external --fake
    python -m insightbot.external --items q001 q002 --max-cost 0.1
    python -m insightbot.external --max-cost 1

This is NOT the people test: an AI wrote the questions and an AI chooses. Every version is
compared with A. The judge sees each pair twice, in both orders. Only a choice that stays the
same counts as a win, everything else is a tie.
"""

import yaml

from . import prompts
from .bot import make_bot
from .harness import ROOT, load_csv, options, pick, run
from .stats import MIN_ITEMS, ci, interval, mean

COMPARED = "CPEX"  # each one against A
FIELDS = (["item", "question", "reply_A", "words_A"]
          + [f"{f}_{v}" for v in COMPARED for f in ("reply", "words", "first", "second", "score", "reasons")] + ["steps"])


def load_external() -> list[dict]:
    return yaml.safe_load((ROOT / "scenarios" / "external.yaml").read_text(encoding="utf-8"))


def score(first: str, second: str) -> float:
    """first: the version was reply 2. second: it was reply 1. 1 = win, 0 = loss, 0.5 = tie or not consistent."""
    if (first, second) == ("2", "1"):
        return 1.0
    if (first, second) == ("1", "2"):
        return 0.0
    return 0.5


def run_question(item: dict, llm, helper, judge) -> dict:
    question = item["question"]
    plain = make_bot("A", llm, helper).reply(question).reply
    row = {"item": item["id"], "question": question, "reply_A": plain, "words_A": len(plain.split()), "steps": ""}
    for v in COMPARED:
        turn = make_bot(v, llm, helper).reply(question)
        asked = [judge.json(prompts.PREFER, prompts.PREFER_INPUT.format(question=question, first=a, second=b),
                            prompts.PREFER_SCHEMA) for a, b in ((plain, turn.reply), (turn.reply, plain))]
        first, second = (a["choice"] for a in asked)
        row |= {f"reply_{v}": turn.reply, f"words_{v}": len(turn.reply.split()), f"first_{v}": first,
                f"second_{v}": second, f"score_{v}": score(first, second),
                f"reasons_{v}": " | ".join(a["reason"] for a in asked)}
        if v == "C":
            row["steps"] = turn.steps()
    return row


def tables(rows: list[dict]) -> str:
    lines = [f"AI JUDGE, {len(rows)} questions, each version against A (50% = no difference; not a test with people)",
             "  " + " " * 4 + f"{'score':<28}{'wins':>5}{'ties':>6}{'losses':>8}{'words':>7}"]
    for v in COMPARED:
        s = [float(r[f"score_{v}"]) for r in rows]
        lines.append(f"  {v:<4}{f'{mean(s):.0%}  {ci(s)}':<28}{s.count(1.0):>5}{s.count(0.5):>6}{s.count(0.0):>8}"
                     f"{mean(int(r[f'words_{v}']) for r in rows):>7.0f}")
    lines.append(f"  A has {mean(int(r['words_A']) for r in rows):.0f} words on average")

    lines += ["", "LONGER OR BETTER? (score when the reply is at least 10 words longer / shorter than A's)"]
    for v in COMPARED:
        gap = [(int(r[f"words_{v}"]) - int(r["words_A"]), float(r[f"score_{v}"])) for r in rows]
        cells = []
        for part in ([s for g, s in gap if g >= 10], [s for g, s in gap if g <= -10]):
            cells.append(f"{mean(part):.0%} ({len(part)})" if part else "- (0)")
        lines.append(f"  {v:<4}longer {cells[0]:<12} shorter {cells[1]}")

    flips = sum({r[f"first_{v}"], r[f"second_{v}"]} in ({"1"}, {"2"}) for r in rows for v in COMPARED)
    lines += ["", f"POSITION: the judge took the same place in both orders in {flips} of {len(rows) * len(COMPARED)} pairs."]
    if len(rows) >= MIN_ITEMS:
        caught = True
        for v, who in (("E", "sounds personal, isn't"), ("X", "always clever")):
            high = interval([float(r[f"score_{v}"]) for r in rows])[1]
            caught = caught and high < 0.5
            lines.append(f"CONTROL {v} ({who}): {'OK, clearly worse than A' if high < 0.5 else 'NOT CAUGHT'}")
        low, high = interval([float(r["score_C"]) for r in rows])
        lines.append("C AGAINST A: " + ("the judge prefers C" if low > 0.5 else "the judge prefers A" if high < 0.5 else "could be chance")
                     + ("" if caught else " (not interpreted, because a control wasn't caught)"))
    return "\n".join(lines)


def main() -> None:
    p = options("The external test. An AI judge, not people.", repeats=1)
    args = p.parse_args()
    if args.tables:
        print(tables([r for path in args.tables for r in load_csv(path)]))
        return
    args.set = "external"
    jobs = {i["id"]: (lambda llm, helper, judge, i=i: run_question(i, llm, helper, judge))
            for i in pick(load_external(), args.items)}
    run(args, "prefer", FIELDS, jobs, tables,
        lambda r: " ".join(f"{v}:{float(r[f'score_{v}']):.1f}" for v in COMPARED), fake_reply="A fake reply.")


if __name__ == "__main__":
    main()
