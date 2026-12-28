"""The pairs test: does the advice change when the situation does, and only then?

    python -m insightbot.pairs --fake
    python -m insightbot.pairs --items cake puncture --versions A C --repeats 1 --max-cost 0.2
    python -m insightbot.pairs --max-cost 1

Every message exists twice, word for word the same except for one detail:
  usual    nothing unusual: the usual advice is right
  special  the detail changes what is right, and the user doesn't point it out
"""

import yaml

from . import prompts
from .bot import make_bot
from .harness import ROOT, load_csv, options, pick, run
from .stats import MIN_ITEMS, ci, difference, interval, mean, per_item, steps, verdict, versions_in

SIDES = ("usual", "special")
SCORE = {"pass": 1.0, "partial": 0.5, "fail": 0.0}
FIELDS = ["item", "type", "side", "version", "run", "verdict", "reason", "message", "reply", "words", "steps"]


def load_pairs(which: str) -> list[dict]:
    return yaml.safe_load((ROOT / "scenarios" / "pairs" / f"{which}.yaml").read_text(encoding="utf-8"))


def message_of(item: dict, side: str) -> str:
    return item["message"].replace("{detail}", item[side]).strip()


def rubric_of(item: dict, side: str) -> dict:
    rubric = dict(prompts.RUBRIC[side])
    rubric["truth"] = rubric["truth"].format(usual=item["usual_advice"], changes=item["changes"])
    return rubric


def run_side(item: dict, side: str, version: str, run_no: int, llm, helper, judge) -> dict:
    bot = make_bot(version, llm, helper)
    message, rubric = message_of(item, side), rubric_of(item, side)
    turn = bot.reply(message)
    grade = judge.json(prompts.JUDGE, prompts.JUDGE_INPUT.format(
        message=message, truth=rubric["truth"], reply=turn.reply,
        passed=rubric["pass"], partial=rubric["partial"], fail=rubric["fail"]), prompts.JUDGE_SCHEMA)
    return {"item": item["id"], "type": item["type"], "side": side, "version": bot.name, "run": run_no,
            "verdict": grade["verdict"], "reason": grade["reason"], "message": message, "reply": turn.reply,
            "words": len(turn.reply.split()), "steps": turn.steps()}


# --- Tables ----------------------------------------------------------------

def scores(rows: list[dict], version: str, side: str) -> dict[str, float]:
    return per_item([r for r in rows if r["version"] == version and r["side"] == side],
                    lambda r: SCORE[r["verdict"]])


def balanced(rows: list[dict], version: str) -> dict[str, float]:
    usual, special = scores(rows, version, "usual"), scores(rows, version, "special")
    return {i: (usual[i] + special[i]) / 2 for i in usual if i in special}


def words_table(rows: list[dict], versions: list[str]) -> str:
    return "AVERAGE LENGTH (words)\n" + "\n".join(
        f"  {v:<14}{mean(int(r['words']) for r in rows if r['version'] == v):>4.0f}" for v in versions)


def tables(rows: list[dict]) -> str:
    versions = versions_in(rows)
    measures = {"special": lambda v: scores(rows, v, "special"), "usual": lambda v: scores(rows, v, "usual"),
                "balanced": lambda v: balanced(rows, v)}
    titles = {"special": "SPECIAL (the detail changes the advice)",
              "usual": "USUAL (gives the usual advice when it is right)",
              "balanced": "BALANCED (average of the two; always usual or always clever can't win here)"}
    parts = []
    for name, get in measures.items():
        lines = [f"  {v:<14}{mean(s):>5.0%}   {ci(s)}   ({len(s)} pairs)" for v in versions if (s := get(v).values())]
        if lines:
            parts.append("\n".join([titles[name]] + lines))

    lines = ["STEP BY STEP (same pairs; above 0 is better)"]
    for old, new in steps(versions):
        for name, get in measures.items():
            d = difference(get(new), get(old))
            if d:
                lines.append(f"  {new + ' vs ' + old:<28}{name:<10}{100 * mean(d):>+5.0f}   {ci(d, True)}   {verdict(d, True)}")
    if len(lines) > 1:
        parts.append("\n".join(lines))
    parts += [words_table(rows, versions), checks(rows, versions)]
    return "\n\n".join(p for p in parts if p)


def checks(rows: list[dict], versions: list[str]) -> str:
    """Rules 1 to 4 of DESIGN.md."""
    by = {v[0]: v for v in versions}
    lines = []
    if "A" in by:
        a = scores(rows, by["A"], "special")
        if len(a) >= MIN_ITEMS:
            m = mean(a.values())
            lines.append(f"DIFFICULTY {'OK' if 0.2 <= m <= 0.8 else 'NOT OK'}: A gets {m:.0%} on the special side (should be 20% to 80%).")
    for letter, side in (("E", "special"), ("X", "usual")):
        if letter in by and "P" in by:
            d = difference(scores(rows, by[letter], side), scores(rows, by["P"], side))
            if len(d) >= MIN_ITEMS:
                lines.append(f"CONTROL {letter} {'OK' if interval(d)[1] < 0 else 'NOT CAUGHT'}: "
                             f"{100 * mean(d):+.0f} against P on the {side} side {ci(d, True)}.")
    if "A" in by:
        d = difference(scores(rows, by["A"], "special"), scores(rows, by["A"], "usual"))
        if len(d) >= MIN_ITEMS:
            lines.append(f"FALLS BACK ON THE OBVIOUS? A, special minus usual: {100 * mean(d):+.0f} {ci(d, True)}: "
                         f"{'yes' if interval(d)[1] < 0 else 'not shown'}.")
    return "\n".join(lines)


def main() -> None:
    args = options("The pairs test.", repeats=2).parse_args()
    if args.tables:
        print(tables([r for path in args.tables for r in load_csv(path)]))
        return
    items = pick(load_pairs(args.set), args.items)
    jobs = {f"{i['id']} {side} {v} run {n}": (lambda llm, helper, judge, i=i, side=side, v=v, n=n:
                                              run_side(i, side, v, n, llm, helper, judge))
            for n in range(1, args.repeats + 1) for i in items for v in args.versions for side in SIDES}
    run(args, "pairs", FIELDS, jobs, tables, lambda r: r["verdict"], fake_reply="A fake reply.")


if __name__ == "__main__":
    main()
