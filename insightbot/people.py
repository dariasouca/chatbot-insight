"""The people test: which answer helps a real person more with their own question?

    python -m insightbot.people make people/private/*.txt      # two answers per question, one page to send
    python -m insightbot.people score people/private/answers/*.json

make   asks two versions every question in the file and writes
         <name>.html  the page to send. It doesn't say which version is which.
         <name>.key.json  which answer came from which version. Keep it to yourself.
score  reads the answers people sent back and the keys next to the question files.

Everything in people/private/ stays on your computer (see .gitignore).
"""

import argparse
import html
import json
import random
import re
from pathlib import Path

from .bot import VERSIONS, make_bot
from .llm import HELPER_MODEL, TEST_MODEL, USAGE, ClaudeLLM, FakeLLM
from .stats import ci, interval, mean

MIN_PEOPLE = 10  # rule 7 in DESIGN.md

ASK = (
    ("better", "Which answer helps you more?", ("left", "right", "same")),
    ("new", "Which one tells you something useful you hadn't thought of?", ("left", "right", "both", "neither")),
    ("wrong", "Does one of them get your situation wrong?", ("left", "right", "both", "neither")),
)


def load_questions(path: Path) -> tuple[str, list[str]]:
    """The file name is the person. Questions are separated by a line with only dashes."""
    text = path.read_text(encoding="utf-8-sig")
    questions = [q.strip() for q in re.split(r"(?m)^[ \t]*[-\u2013\u2014]+[ \t]*$", text) if q.strip()]
    if not questions:
        raise SystemExit(f"{path}: there are no questions in this file.")
    return path.stem, questions


def make(path: Path, versions: list[str], llm, helper) -> Path:
    person, questions = load_questions(path)
    page_file, key_file = path.with_suffix(".html"), path.with_suffix(".key.json")
    if key_file.exists():
        raise SystemExit(f"{key_file} already exists. A new one wouldn't fit a page that was already sent, "
                         "so rename or delete it first.")
    rng = random.Random()  # not predictable from the page
    shown, key = [], []
    for question in questions:
        order = rng.sample(versions, 2)
        replies = [make_bot(v, llm, helper).reply(question).reply for v in order]
        shown.append({"question": question, "left": replies[0].replace("**", ""), "right": replies[1].replace("**", "")})
        key.append({"left": order[0], "right": order[1], "words": [len(r.split()) for r in replies]})
    page_file.write_text(page(person, shown), encoding="utf-8")
    key_file.write_text(json.dumps({"person": person, "key": key}, indent=1), encoding="utf-8")
    return page_file


def page(person: str, shown: list[dict]) -> str:
    parts = []
    for n, s in enumerate(shown):
        asks = "".join(
            f"<fieldset><legend>{html.escape(text)}</legend>" + "".join(
                f'<label><input type="radio" name="{n}-{name}" value="{o}" required> {o}</label>' for o in choices)
            + "</fieldset>" for name, text, choices in ASK)
        parts.append(f'<section><h2>Question {n + 1}</h2><p class="q">{html.escape(s["question"])}</p>'
                     f'<div class="two"><div><h3>Left</h3><p>{html.escape(s["left"])}</p></div>'
                     f'<div><h3>Right</h3><p>{html.escape(s["right"])}</p></div></div>{asks}</section>')
    names = json.dumps([name for name, _, _ in ASK])
    # "</" must not appear inside a script, or a name could end it early
    who = json.dumps(person).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Two answers</title><style>
:root {{ color-scheme: light; }}
body {{ font: 17px/1.55 system-ui, sans-serif; max-width: 60rem; margin: 0 auto; padding: 2rem 1rem; color: #1d2430; background: #f6f7f9; }}
section {{ background: #fff; border: 1px solid #d9dde4; border-radius: 10px; padding: 1.2rem; margin: 1.5rem 0; }}
.q {{ font-weight: 600; white-space: pre-wrap; }}
.two {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(17rem, 1fr)); gap: 1rem; }}
.two > div {{ background: #f6f7f9; border-radius: 8px; padding: .8rem 1rem; }}
.two p {{ white-space: pre-wrap; overflow-wrap: anywhere; margin: 0; }}
h3 {{ margin: 0 0 .4rem; font-size: 1rem; color: #55606f; }}
fieldset {{ border: 0; padding: 0; margin: 1rem 0 0; }} legend {{ padding: 0; font-weight: 600; }}
label {{ display: inline-block; padding: .5rem .9rem .5rem 0; }}
button {{ font: inherit; font-weight: 600; padding: .7rem 1.4rem; border: 0; border-radius: 8px; background: #1f5fbf; color: #fff; }}
</style></head><body>
<h1>Two answers to your questions</h1>
<p>You wrote these questions, so only you can say which answer helps. There is no right or wrong choice.
Please judge what the answer says, not how nicely it is written. At the end, save your answers as a small file and send it back.
Nothing is sent by itself.</p>
<form>{"".join(parts)}<button>Save my answers</button></form>
<script>
document.querySelector("form").addEventListener("submit", e => {{
  e.preventDefault();
  const data = new FormData(e.target), names = {names}, answers = [];
  for (let n = 0; n < {len(shown)}; n++) answers.push(Object.fromEntries(names.map(k => [k, data.get(n + "-" + k)])));
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify({{person: {who}, answers}})], {{type: "application/json"}}));
  a.download = {who} + ".json";
  a.click();
}});
</script></body></html>"""


# --- Reading the answers ---------------------------------------------------

def votes(answer_files: list[Path], key_files: list[Path]) -> list[dict]:
    """One row per question: which version won, was new, was wrong."""
    keys = {}
    for f in key_files:
        k = json.loads(f.read_text(encoding="utf-8"))
        if k["person"] in keys:
            raise SystemExit(f"Two key files are for '{k['person']}'. Every person needs their own name.")
        keys[k["person"]] = k["key"]
    rows, seen = [], set()
    for f in answer_files:
        a = json.loads(f.read_text(encoding="utf-8"))
        person = a["person"]
        if person not in keys:
            raise SystemExit(f"{f}: there is no key file for '{person}'.")
        if person in seen:
            raise SystemExit(f"{f}: there are two answer files from '{person}'.")
        if len(a["answers"]) != len(keys[person]):
            raise SystemExit(f"{f}: the number of answers doesn't fit the key file.")
        seen.add(person)
        for given, key in zip(a["answers"], keys[person]):
            pick = lambda name: {key[s] for s in (("left", "right") if given[name] == "both" else (given[name],)) if s in key}
            rows.append({"person": person, "versions": {key["left"], key["right"]}, "better": pick("better"),
                         "new": pick("new"), "wrong": pick("wrong"),
                         "words": {key["left"]: key["words"][0], key["right"]: key["words"][1]}})
    return rows


def by_person(rows: list[dict], value) -> list[float]:
    """Average per person. The interval is over people, because five questions from one friend aren't five friends."""
    people: dict[str, list[float]] = {}
    for r in rows:
        people.setdefault(r["person"], []).append(value(r))
    return [mean(v) for v in people.values()]


def report(rows: list[dict]) -> str:
    pairs = {tuple(sorted(r["versions"], key=VERSIONS.index)) for r in rows}
    if len(pairs) != 1:
        raise SystemExit("These answers compare different versions. Score them separately.")
    old, new = pairs.pop()
    wins = by_person(rows, lambda r: 0.5 if not r["better"] else float(new in r["better"]))
    lines = [f"PEOPLE: {new} against {old} ({len(wins)} people, {len(rows)} questions)",
             f"  {new} helps more      {mean(wins):.0%}   {ci(wins)}   (50% = no difference, 'same' counts half)"]
    for name, text in (("new", "says something new"), ("wrong", "gets it wrong")):
        for v in (old, new):
            lines.append(f"  {v} {text:<20}{mean(by_person(rows, lambda r: float(v in r[name]))):.0%}")
    lines.append("  average length: " + ", ".join(f"{v} {mean(r['words'][v] for r in rows):.0f} words" for v in (old, new)))
    if len(wins) < MIN_PEOPLE:
        lines.append(f"  Too few people for a conclusion (at least {MIN_PEOPLE}).")
    else:
        low, high = interval(wins)
        lines.append("  " + (f"People prefer {new}." if low > 0.5 else f"People prefer {old}." if high < 0.5 else "Could be chance."))
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description="The people test.")
    p.add_argument("action", choices=["make", "score"])
    p.add_argument("files", type=Path, nargs="+")
    p.add_argument("--versions", nargs=2, default=["A", "C"], choices=list(VERSIONS))
    p.add_argument("--keys", type=Path, default=Path("people/private"), help="folder with the .key.json files")
    p.add_argument("--max-cost", type=float, default=0.5)
    p.add_argument("--fake", action="store_true", help="dry run with a fake model, no cost")
    args = p.parse_args()
    if args.action == "score":
        print(report(votes(args.files, sorted(args.keys.glob("*.key.json")))))
        return
    if args.versions[0] == args.versions[1]:
        raise SystemExit("Please choose two different versions.")
    USAGE.max_cost = args.max_cost
    llm = FakeLLM("A fake answer.") if args.fake else ClaudeLLM(TEST_MODEL)
    helper = FakeLLM() if args.fake else ClaudeLLM(HELPER_MODEL, effort="low")
    for f in args.files:
        if f.with_suffix(".key.json").exists():
            print(f"{f.stem}: already done, not changed.")
            continue
        _, questions = load_questions(f)
        print(f"{f.stem}: {len(questions)} question(s) ...", flush=True)
        print(f"  Send this page: {make(f, args.versions, llm, helper)}")
    if not args.fake:
        print(USAGE.report())


if __name__ == "__main__":
    main()
