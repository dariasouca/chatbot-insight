"""The match test: could this advice have been given to anybody?

    python -m insightbot.match --fake
    python -m insightbot.match --items money --versions A C --repeats 1 --max-cost 0.2
    python -m insightbot.match --max-cost 1

Four people ask the same question. The bot answers one of them. The answer is boiled down
to its bare advice, without anything about the person. Another model then guesses which of
the four it was for. Interchangeable advice gets 25%, by luck. Plain code counts the hits.
"""

import random

import yaml

from . import prompts
from .bot import make_bot
from .harness import ROOT, load_csv, options, pick, run
from .pairs import words_table
from .stats import MIN_ITEMS, ci, difference, interval, mean, per_item, steps, verdict, versions_in

CHANCE = 0.25
FIELDS = ["item", "group", "version", "run", "hit", "guessed", "message", "reply", "advice", "words", "steps"]


def load_groups(which: str) -> list[dict]:
    return yaml.safe_load((ROOT / "scenarios" / "match" / f"{which}.yaml").read_text(encoding="utf-8"))


def message_of(group: dict, person: str) -> str:
    """`common` is what all four have in common (only in the harder groups)."""
    return " ".join(filter(None, (group.get("common"), group["people"][person].strip(), group["question"])))


def run_person(group: dict, person: str, version: str, run_no: int, llm, helper, judge) -> dict:
    bot = make_bot(version, llm, helper)
    message = message_of(group, person)
    turn = bot.reply(message)
    advice = judge.json(prompts.BOIL_DOWN, prompts.BOIL_DOWN_INPUT.format(
        question=group["question"], reply=turn.reply), prompts.BOIL_DOWN_SCHEMA)["advice"][:3]
    # A new order every time, but the same one for every version, so that it is fair.
    order = list(group["people"])
    random.Random(f"{group['id']} {person} {run_no}").shuffle(order)
    answer = judge.json(prompts.MATCH, prompts.MATCH_INPUT.format(
        question=" ".join(filter(None, (group.get("common"), group["question"]))),
        people="\n".join(f"{n}. {group['people'][p].strip()}" for n, p in enumerate(order, 1)),
        advice="\n".join(f"- {a}" for a in advice) or "(none)"), prompts.MATCH_SCHEMA)
    guessed = order[int(answer["person"]) - 1]
    return {"item": f"{group['id']}/{person}", "group": group["id"], "version": bot.name, "run": run_no,
            "hit": int(guessed == person), "guessed": guessed, "message": message, "reply": turn.reply,
            "advice": " | ".join(advice), "words": len(turn.reply.split()), "steps": turn.steps()}


# --- Tables ----------------------------------------------------------------

def hits(rows: list[dict], version: str) -> dict[str, float]:
    return per_item([r for r in rows if r["version"] == version], lambda r: float(r["hit"]))


def tables(rows: list[dict]) -> str:
    versions = versions_in(rows)
    lines = ["MATCH (the person is recognised from the bare advice; pure luck is 25%)"]
    for v in versions:
        s = hits(rows, v).values()
        lines.append(f"  {v:<14}{mean(s):>5.0%}   {ci(s)}   ({len(s)} people)")
    parts = ["\n".join(lines)]
    lines = ["STEP BY STEP (same people; above 0 is better)"]
    for old, new in steps(versions):
        d = difference(hits(rows, new), hits(rows, old))
        if d:
            lines.append(f"  {new + ' vs ' + old:<28}{100 * mean(d):>+5.0f}   {ci(d, True)}   {verdict(d, True)}")
    if len(lines) > 1:
        parts.append("\n".join(lines))
    parts += [words_table(rows, versions), checks(rows, versions)]
    return "\n\n".join(p for p in parts if p)


def checks(rows: list[dict], versions: list[str]) -> str:
    """Rules 1 and 2 of DESIGN.md."""
    by = {v[0]: v for v in versions}
    lines = []
    if "A" in by and len(a := hits(rows, by["A"])) >= MIN_ITEMS:
        m = mean(a.values())
        lines.append(f"DIFFICULTY {'OK' if 0.35 <= m <= 0.85 else 'NOT OK'}: A is recognised in {m:.0%} (should be 35% to 85%).")
    if "E" in by and "P" in by:
        d = difference(hits(rows, by["E"]), hits(rows, by["P"]))
        if len(d) >= MIN_ITEMS:
            lines.append(f"CONTROL E {'OK' if interval(d)[1] < 0 else 'NOT CAUGHT'}: {100 * mean(d):+.0f} against P {ci(d, True)}.")
    return "\n".join(lines)


def main() -> None:
    args = options("The match test.", repeats=2).parse_args()
    if args.tables:
        print(tables([r for path in args.tables for r in load_csv(path)]))
        return
    groups = pick(load_groups(args.set), args.items)
    jobs = {f"{g['id']}/{p} {v} run {n}": (lambda llm, helper, judge, g=g, p=p, v=v, n=n:
                                           run_person(g, p, v, n, llm, helper, judge))
            for n in range(1, args.repeats + 1) for g in groups for p in g["people"] for v in args.versions}
    run(args, "match", FIELDS, jobs, tables, lambda r: "recognised" if str(r["hit"]) == "1" else f"taken for {r['guessed']}",
        fake_reply="A fake reply.")


if __name__ == "__main__":
    main()
