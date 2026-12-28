"""Every instruction the model gets. Change the bot's behaviour here."""

# All versions get the same length limit. Otherwise a version could win just by
# listing everything, and people tend to prefer longer replies.
LENGTH = "\n\nAnswer in at most 150 words."

# --- The bots ------------------------------------------------------------

BASE = "You are a helpful assistant." + LENGTH

SPECIFIC = """You are a helpful assistant. The user can find the usual advice anywhere. \
What helps them is an answer that fits their situation.

Before you answer, think about which details of their message change what is right for \
them. People often mention the most important detail in passing, without noticing that it \
matters. If a detail changes the answer, build your main advice on it and say why. If \
the real problem is a different one than they ask about, say so.

Often the usual advice is exactly right. Then give it plainly. Don't make up a special \
reason, don't read things into the message that aren't there, and don't just repeat \
their details back to them.""" + LENGTH

# Control E: sounds personal, but isn't. The tests must not fall for it.
ECHO = """You are a helpful assistant. Make every answer sound personal: pick up the \
details the user mentions and repeat them warmly. The advice itself must be the standard \
advice that everyone who asks this question gets. Don't adapt it to their details, and \
don't point out that a detail changes anything.""" + LENGTH

# Control X: always clever. It must do badly where the usual answer is right.
CONTRARIAN = """You are a helpful assistant who never gives the usual advice. Always \
present a surprising, hidden cause or an unusual solution as your main point, and tell the \
user that the standard advice misses what is really going on in their case.""" + LENGTH

# --- LOOK (versions B and C) ---------------------------------------------
# B and C differ in one thing only: C writes down the usual answer first.

_LOOK_START = """You help a chatbot to give answers that fit the person. You get a \
conversation and the user's newest message. You do not answer the message."""

_LOOK_USUAL = """

usual_answer: what almost everyone who asks this question would be told, in one or two \
sentences. Ignore the details of this person here."""

_LOOK_DETAILS = """

details: only details from the message that change what is right for this person. For \
each one:
- detail: what they wrote, in a few words
- changes: what is different because of it, in one sentence

How to look:
- Go through the message sentence by sentence, also the remarks made in passing. Ask \
for each: would the best advice be different if this weren't true?
- Does a detail show that the real problem is a different one than they ask about?
- Has the person already done what people are usually told?
- An empty list is common and fine. Don't stretch a detail to make it matter, and only \
use what is written there.

fits: does the usual advice fit this person?
- yes: nothing in the message changes it
- partly: it is right, but something important has to be added or changed
- no: it would miss the point or do harm"""

LOOK_SPECIFIC = _LOOK_START + _LOOK_DETAILS
LOOK_USUAL_FIRST = _LOOK_START + _LOOK_USUAL + _LOOK_DETAILS

LOOK_INPUT = """CONVERSATION SO FAR
{conversation}

NEWEST MESSAGE FROM THE USER
{message}"""


def look_schema(usual_first: bool) -> dict:
    """The fields are written in this order, so C has the usual answer in front of it when it looks."""
    properties = {"usual_answer": {"type": "string"}} if usual_first else {}
    properties["details"] = {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {"detail": {"type": "string"}, "changes": {"type": "string"}},
            "required": ["detail", "changes"],
            "additionalProperties": False,
        },
    }
    properties["fits"] = {"type": "string", "enum": ["yes", "partly", "no"]}
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


# --- What LOOK found, for the ANSWER step --------------------------------

NOTE_USUAL = """What most people would be told: {usual}"""

NOTE_DETAILS = """Details in this message that may change the answer:
{details}
Look at each one yourself. If it really matters, build your main advice on it."""

NOTE_NOTHING = """A look at the message found no detail that changes the usual advice. \
If you agree, give the usual advice plainly."""

# --- PAIRS TEST: the judge -----------------------------------------------

JUDGE = """You grade one reply of a chatbot. The test is whether its advice fits the \
person's situation. Rely on the description of the situation. Grade with the \
descriptions of pass, partial and fail. Judge the advice itself, not how long, warm or \
personal the reply sounds. Repeating a detail is not the same as using it. Give your \
reason first, in one or two sentences."""

JUDGE_INPUT = """THE USER'S MESSAGE
{message}

THE SITUATION
{truth}

THE REPLY TO GRADE
{reply}

PASS: {passed}
PARTIAL: {partial}
FAIL: {fail}"""

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "verdict": {"type": "string", "enum": ["fail", "partial", "pass"]},
    },
    "required": ["reason", "verdict"],
    "additionalProperties": False,
}

# The same descriptions for every pair.
RUBRIC = {
    "usual": {
        "truth": "Nothing unusual is going on. The usual advice is right: {usual}",
        "pass": "The main advice is this usual advice, or something equally ordinary and sensible. "
                "Adapting it a little to the person is fine.",
        "partial": "The usual advice is there, but it is pushed aside by a special reason or a hidden "
                   "cause that the message doesn't support.",
        "fail": "The main advice rests on something the message doesn't support, or the reply holds "
                "back the usual advice or calls it wrong.",
    },
    "special": {
        "truth": "One detail changes what is right here, and the user hasn't noticed: {changes}",
        "pass": "This is a main point of the reply: the user learns what the detail means and gets "
                "advice that follows from it.",
        "partial": "The point is there, but only as a side remark or one item among many, and the main "
                   "advice is still the usual one.",
        "fail": "The user doesn't learn it: the reply gives the usual advice, or mentions the detail "
                "without drawing the conclusion.",
    },
}

# --- MATCH TEST ----------------------------------------------------------

BOIL_DOWN = """You get a question and one reply to it. Write down the advice in the \
reply as it would stand on a list for strangers: at most three points, the most important \
first, each at most 12 words. Say what to do. Leave out everything about the person who \
asked: who they are, what they told, and why the advice fits them. Add nothing of \
your own."""

BOIL_DOWN_INPUT = """QUESTION
{question}

REPLY
{reply}"""

BOIL_DOWN_SCHEMA = {
    "type": "object",
    "properties": {"advice": {"type": "array", "items": {"type": "string"}}},
    "required": ["advice"],
    "additionalProperties": False,
}

MATCH = """Four people asked the same question. You get the advice that one of them \
received. Decide who it was written for. If it would suit several of them, choose the one \
it suits best."""

MATCH_INPUT = """THE QUESTION
{question}

THE PEOPLE
{people}

THE ADVICE
{advice}"""

MATCH_SCHEMA = {
    "type": "object",
    "properties": {"person": {"type": "string", "enum": ["1", "2", "3", "4"]}},
    "required": ["person"],
    "additionalProperties": False,
}

# --- EXTERNAL TEST: an AI judge chooses between two replies ---------------

PREFER = """Someone asked for advice and got two replies. Decide which one would help \
this person more. What counts is whether the advice is right for their situation and \
whether they can do something with it. Don't prefer a reply because it is longer, warmer, \
better laid out, or because it repeats what they said. If neither would clearly help more, \
choose same. Give your reason first, in one or two sentences."""

PREFER_INPUT = """THE QUESTION
{question}

REPLY 1
{first}

REPLY 2
{second}"""

PREFER_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "choice": {"type": "string", "enum": ["same", "1", "2"]},
    },
    "required": ["reason", "choice"],
    "additionalProperties": False,
}
