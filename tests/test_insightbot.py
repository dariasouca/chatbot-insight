"""Automatic checks. No API key, no cost."""

import json

import pytest

from insightbot import check_judge, external, match, pairs, people, prompts
from insightbot.bot import VERSIONS, make_bot
from insightbot.harness import load_csv
from insightbot.llm import Declined, FakeLLM


# --- examples ---

@pytest.mark.parametrize("which,count", [("dev", 14), ("dev2", 16), ("heldout", 20)])
def test_pairs_are_well_formed(which, count):
    items = pairs.load_pairs(which)
    assert len(items) == count == len({i["id"] for i in items})
    for i in items:
        assert set(i) == {"id", "type", "message", "usual", "special", "usual_advice", "changes"}
        assert i["type"] in ("cause", "fit") and i["message"].count("{detail}") == 1
        usual, special = (pairs.message_of(i, s) for s in pairs.SIDES)
        assert usual != special and "{" not in usual + special
        # Neither form should stand out by its length.
        assert abs(len(i["usual"]) - len(i["special"])) <= 60


@pytest.mark.parametrize("which,count", [("dev", 6), ("dev2", 6), ("heldout", 5)])
def test_groups_are_well_formed(which, count):
    groups = match.load_groups(which)
    assert len(groups) == count
    for g in groups:
        assert len(g["people"]) == 4 and g["question"].endswith("?")
        lengths = [len(t) for t in g["people"].values()]
        assert max(lengths) < 2.5 * min(lengths)
        # In the harder groups the shared part is told once, and every message contains it.
        assert ("common" in g) == (which != "dev")
        assert all(match.message_of(g, p).startswith(g.get("common", "")) for p in g["people"])


def test_heldout_shares_nothing_with_dev():
    for load in (pairs.load_pairs, match.load_groups):
        dev = {x["id"] for which in ("dev", "dev2") for x in load(which)}
        assert not dev & {x["id"] for x in load("heldout")}


# --- bots ---

class Recorder(FakeLLM):
    def __init__(self, reply="ok", answer=None):
        super().__init__(reply)
        self.seen, self.answer = [], answer

    def chat(self, system, messages, effort=None):
        self.seen.append((system, messages))
        return super().chat(system, messages)

    def json(self, system, prompt, schema):
        self.seen.append((system, prompt, schema))
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer if self.answer is not None else super().json(system, prompt, schema)


def test_every_version_has_the_same_length_limit():
    for v in VERSIONS:
        llm = Recorder()
        make_bot(v, llm, FakeLLM()).reply("Hi")
        assert llm.seen[-1][0].endswith(prompts.LENGTH)


def test_b_and_c_differ_only_in_the_usual_answer():
    found = {"details": [{"detail": "no lift", "changes": "it must be light"}], "fits": "partly"}
    notes = {}
    for v, look in (("B", found), ("C", {"usual_answer": "Buy a good one.", **found})):
        llm, helper = Recorder(), Recorder(answer=look)
        turn = make_bot(v, llm, helper).reply("Which bike?")
        assert ("usual_answer" in helper.seen[0][2]["properties"]) == (v == "C")
        assert llm.seen[0][0] == prompts.SPECIFIC and "no lift -> it must be light" in turn.steps()
        notes[v] = llm.seen[0][1][-1]["content"]
    assert notes["C"] == prompts.NOTE_USUAL.format(usual="Buy a good one.") + "\n\n" + notes["B"]
    assert list(prompts.look_schema(True)["properties"])[0] == "usual_answer"


def test_nothing_special_leads_to_the_plain_note():
    llm = Recorder()
    make_bot("B", llm, Recorder(answer={"details": [], "fits": "yes"})).reply("Hi")
    assert llm.seen[0][1][-1]["content"] == prompts.NOTE_NOTHING


def test_declined_step_still_gives_an_answer():
    turn = make_bot("C", FakeLLM("fine"), Recorder(answer=Declined("m", "x"))).reply("Hi")
    assert turn.reply == "fine" and turn.steps() == "(declined: x)"


def test_notes_are_not_kept_in_the_history():
    bot = make_bot("C", FakeLLM(), FakeLLM())
    bot.reply("Hi")
    assert [m["role"] for m in bot.history] == ["user", "assistant"]


# --- pairs ---

def pair_rows(table):
    """{version: (usual verdict, special verdict)} for six pairs"""
    return [{"item": f"i{n}", "type": "fit", "side": side, "version": v, "verdict": verdict, "words": "100"}
            for v, both in table.items() for n in range(6) for side, verdict in zip(pairs.SIDES, both)]


def test_always_usual_and_always_clever_both_get_half():
    rows = pair_rows({"A-plain": ("pass", "fail"), "X-contrarian": ("fail", "pass")})
    for v in ("A-plain", "X-contrarian"):
        assert set(pairs.balanced(rows, v).values()) == {0.5}


def test_pair_tables_and_controls():
    text = pairs.tables(pair_rows({"A-plain": ("pass", "partial"), "P-prompt": ("pass", "pass"),
                                   "E-echo": ("pass", "fail"), "X-contrarian": ("fail", "pass")}))
    assert "DIFFICULTY OK" in text and "CONTROL E OK" in text and "CONTROL X OK" in text
    assert "usual: -50 (95% -50 to -50): yes" in text
    assert "P-prompt vs A-plain" in text and "better" in text
    weak = pairs.tables(pair_rows({"P-prompt": ("pass", "pass"), "E-echo": ("pass", "pass")}))
    assert "CONTROL E NOT CAUGHT" in weak


def test_judge_gets_the_truth_but_not_the_version():
    judge = Recorder(answer={"reason": "r", "verdict": "pass"})
    item = pairs.load_pairs("dev")[0]
    pairs.run_side(item, "special", "C", 1, FakeLLM("REPLY"), FakeLLM(), judge)
    assert item["changes"] in judge.seen[0][1] and "REPLY" in judge.seen[0][1]
    assert "usualfirst" not in judge.seen[0][1]


# --- match ---

class Matcher(FakeLLM):
    """Sums up to a fixed advice, then always picks person 1."""

    def __init__(self):
        super().__init__()
        self.prompts = []

    def json(self, system, prompt, schema):
        self.prompts.append(prompt)
        return {"advice": ["Cook soup"]} if system == prompts.BOIL_DOWN else {"person": "1"}


def test_matcher_sees_only_the_bare_advice():
    group, judge = match.load_groups("dev2")[0], Matcher()
    row = match.run_person(group, "waste", "A", 1, FakeLLM("SECRET REPLY"), FakeLLM(), judge)
    boil, guess = judge.prompts
    assert "SECRET REPLY" in boil and not any(t.strip() in boil for t in group["people"].values())
    assert guess.count(group["common"]) == 1 and "SECRET REPLY" not in guess and "Cook soup" in guess
    assert row["hit"] == int(row["guessed"] == "waste")
    first = guess.split("1. ")[1].split("\n")[0]
    assert group["people"][row["guessed"]].strip() == first


def test_same_order_of_people_for_every_version():
    group, seen = match.load_groups("dev")[0], []
    for v in "AC":
        judge = Matcher()
        match.run_person(group, "father", v, 1, FakeLLM(), FakeLLM(), judge)
        seen.append(judge.prompts[1])
    assert seen[0] == seen[1]


def test_match_table():
    rows = [{"item": f"g/{n}", "version": v, "hit": h, "words": "90"}
            for v, h in (("A-plain", "0"), ("P-prompt", "1"), ("E-echo", "0")) for n in range(6)]
    text = match.tables(rows)
    assert "CONTROL E OK" in text and "DIFFICULTY NOT OK" in text


# --- people ---

def ask_people(tmp_path, choose):
    """Ten people with two questions each. choose(key of one question) -> better"""
    for n in range(10):
        f = tmp_path / f"p{n}.txt"
        f.write_text("One: is it?\n---\nTwo <b>?\n")
        people.make(f, ["A", "C"], FakeLLM("An answer </script>"), FakeLLM())
        key = json.loads((tmp_path / f"p{n}.key.json").read_text())["key"]
        answers = [{"better": choose(k), "new": "both", "wrong": "neither"} for k in key]
        (tmp_path / f"p{n}_answers.json").write_text(json.dumps({"person": f"p{n}", "answers": answers}))
    return people.votes(sorted(tmp_path.glob("*_answers.json")), sorted(tmp_path.glob("*.key.json")))


def test_people_prefer_the_right_version(tmp_path):
    rows = ask_people(tmp_path, lambda k: "left" if k["left"] == "C" else "right")
    text = people.report(rows)
    assert "People prefer C." in text and "10 people, 20 questions" in text and "C says something new" in text


def test_nine_people_are_too_few(tmp_path):
    rows = [r for r in ask_people(tmp_path, lambda k: "left" if k["left"] == "C" else "right") if r["person"] != "p0"]
    assert "Too few people" in people.report(rows) and "prefer" not in people.report(rows)


def test_people_same_is_half(tmp_path):
    assert "C helps more      50%" in people.report(ask_people(tmp_path, lambda k: "same"))


def test_page_is_blind_and_safe(tmp_path):
    ask_people(tmp_path, lambda k: "same")
    page = (tmp_path / "p0.html").read_text()
    assert "usualfirst" not in page and "plain" not in page and "key" not in page
    assert "Two &lt;b&gt;?" in page and page.count("</script>") == 1


def test_a_sent_page_keeps_its_key(tmp_path):
    ask_people(tmp_path, lambda k: "same")
    with pytest.raises(SystemExit):
        people.make(tmp_path / "p0.txt", ["A", "C"], FakeLLM(), FakeLLM())


def test_questions_are_plain_text(tmp_path):
    f = tmp_path / "anna.txt"
    f.write_text("My problem: it's \"odd\" - really.\n\nSecond paragraph?\n\n---\n\n# Two?\n---\n")
    assert people.load_questions(f) == ("anna", ['My problem: it\'s "odd" - really.\n\nSecond paragraph?', "# Two?"])


# --- external ---

def test_external_questions():
    items = external.load_external()
    assert len(items) == 100 == len({i["question"] for i in items})


class Picker(FakeLLM):
    """Always prefers the reply that contains a word, or always the same place."""

    def __init__(self, word=None):
        super().__init__()
        self.word = word

    def json(self, system, prompt, schema):
        second = prompt.split("REPLY 2")[1]
        return {"reason": "r", "choice": "1" if self.word is None else "2" if self.word in second else "1"}


class BySystem(FakeLLM):
    """The plain bot says PLAIN, every other one OTHER."""

    def chat(self, system, messages, effort=None):
        return "PLAIN" if system == prompts.BASE else "OTHER"


@pytest.mark.parametrize("word,expected", [("OTHER", 1.0), ("PLAIN", 0.0), (None, 0.5)])
def test_only_consistent_choices_count(word, expected):
    row = external.run_question({"id": "q", "question": "Q?"}, BySystem(), FakeLLM(), Picker(word))
    assert all(row[f"score_{v}"] == expected for v in external.COMPARED)
    assert set(row) == set(external.FIELDS)


def test_external_table():
    row = external.run_question({"id": "q", "question": "Q?"}, BySystem(), FakeLLM(), Picker("PLAIN"))
    text = external.tables([row] * 6)
    assert "the judge prefers A" in text and "CONTROL E (sounds personal, isn't): OK" in text


# --- checking the judge ---

def test_check_judge_round_trip(tmp_path):
    import csv
    run = tmp_path / "run.csv"
    item = pairs.load_pairs("dev")[0]
    with run.open("w", newline="") as f:
        w = csv.DictWriter(f, ["job"] + pairs.FIELDS)
        w.writeheader()
        for n in range(4):
            w.writerow({"job": str(n), "item": item["id"], "side": "special", "version": "A-plain",
                        "verdict": "pass" if n % 2 else "fail", "reason": "r", "message": "m", "reply": "x"})
    human = check_judge.sample(run, 4)
    rows = load_csv(human)
    text = human.read_text(encoding="utf-8-sig")
    assert "A-plain" not in text
    with human.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["row", "human"])
        w.writerows([[r.get("row") or r["\ufeffrow"], "pass"] for r in rows])
    assert "agree on 2 of 4" in check_judge.score(human)
