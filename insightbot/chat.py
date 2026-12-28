"""Chat in the terminal.   python -m insightbot.chat [--version C] [--show]"""

import argparse

from .bot import VERSIONS, make_bot
from .llm import HELPER_MODEL, TEST_MODEL, USAGE, ClaudeLLM


def main() -> None:
    p = argparse.ArgumentParser(description="Chat with one of the versions.")
    p.add_argument("--version", default="C", choices=list(VERSIONS))
    p.add_argument("--model", default=TEST_MODEL)
    p.add_argument("--show", action="store_true", help="show the usual answer and the details it found")
    args = p.parse_args()
    bot = make_bot(args.version, ClaudeLLM(args.model), ClaudeLLM(HELPER_MODEL, effort="low"))
    print(f"Version {bot.name}. An empty line ends the chat.")
    while message := input("\nYou: ").strip():
        turn = bot.reply(message)
        if args.show and turn.steps():
            print("  [look] " + turn.steps().replace(" | ", "\n  [look] "))
        print(f"\nBot: {turn.reply}")
    print(USAGE.report())


if __name__ == "__main__":
    main()
