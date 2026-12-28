"""The chatbots compared in this project (see DESIGN.md).

A  PlainBot(BASE)         an ordinary assistant
P  PlainBot(SPECIFIC)     the same, told to look for what is specific
B  LookBot                P + LOOK: "which details change the answer?"
C  LookBot(usual_first)   the same, but LOOK writes down the usual answer first
E  PlainBot(ECHO)         control: sounds personal, gives standard advice
X  PlainBot(CONTRARIAN)   control: never gives the usual advice
"""

from dataclasses import dataclass, field

from . import prompts
from .llm import Declined

LOOK_WINDOW = 10  # how many earlier messages the LOOK step sees


@dataclass
class Turn:
    """What happened in one message, so it can be shown or tested."""

    reply: str
    look: dict = field(default_factory=dict)  # what LOOK found (versions B and C)
    declined: str = ""  # set if the API declined the extra step

    def steps(self) -> str:
        """For the results file."""
        if self.declined:
            return self.declined
        if not self.look:
            return ""
        parts = [f"usual: {self.look['usual_answer']}"] if "usual_answer" in self.look else []
        parts += [f"{d['detail']} -> {d['changes']}" for d in self.look["details"]]
        return " | ".join(parts + [f"usual advice fits: {self.look['fits']}"])


def as_text(history: list[dict]) -> str:
    names = {"user": "USER", "assistant": "CHATBOT"}
    return "\n\n".join(f"{names[m['role']]}: {m['content']}" for m in history) or "(empty)"


class PlainBot:
    def __init__(self, llm, system: str, name: str):
        self.llm = llm
        self.system = system
        self.name = name
        self.history: list[dict] = []

    def reply(self, message: str) -> Turn:
        return Turn(self._answer(message))

    def _answer(self, message: str, note: str = "") -> str:
        messages = self.history + [{"role": "user", "content": message}]
        if note:
            # A system message at the end: only for this reply, and not from the user.
            messages.append({"role": "system", "content": note})
        answer = self.llm.chat(self.system, messages)
        self.history += [{"role": "user", "content": message}, {"role": "assistant", "content": answer}]
        return answer


class LookBot(PlainBot):
    """Versions B and C: look at the message first, then answer."""

    def __init__(self, llm, helper, usual_first: bool = False):
        super().__init__(llm, prompts.SPECIFIC, "C-usualfirst" if usual_first else "B-look")
        self.helper = helper
        self.usual_first = usual_first

    def reply(self, message: str) -> Turn:
        try:
            look = self.helper.json(
                prompts.LOOK_USUAL_FIRST if self.usual_first else prompts.LOOK_SPECIFIC,
                prompts.LOOK_INPUT.format(conversation=as_text(self.history[-LOOK_WINDOW:]), message=message),
                prompts.look_schema(self.usual_first),
            )
            return Turn(self._answer(message, make_note(look)), look)
        except Declined as e:  # answer without the extra step, but leave a trace
            return Turn(self._answer(message), declined=f"(declined: {e.category or 'not given'})")


def make_note(look: dict) -> str:
    parts = []
    if look.get("usual_answer"):
        parts.append(prompts.NOTE_USUAL.replace("{usual}", look["usual_answer"]))
    if look["details"]:
        listed = "\n".join(f"- {d['detail']}: {d['changes']}" for d in look["details"])
        parts.append(prompts.NOTE_DETAILS.replace("{details}", listed))
    else:
        parts.append(prompts.NOTE_NOTHING)
    return "\n\n".join(parts)


VERSIONS = "APBCEX"


def make_bot(version: str, llm, helper):
    if version == "A":
        return PlainBot(llm, prompts.BASE, "A-plain")
    if version == "P":
        return PlainBot(llm, prompts.SPECIFIC, "P-prompt")
    if version == "B":
        return LookBot(llm, helper)
    if version == "C":
        return LookBot(llm, helper, usual_first=True)
    if version == "E":
        return PlainBot(llm, prompts.ECHO, "E-echo")
    if version == "X":
        return PlainBot(llm, prompts.CONTRARIAN, "X-contrarian")
    raise ValueError(f"Unknown version: {version} (use {', '.join(VERSIONS)})")
