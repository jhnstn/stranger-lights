"""Interactive CLI for chatting with Stranger Things characters in the Upside Down."""

import random
import sys
import threading
import time

from . import config
from .characters import CHARACTERS
from .presence import PresenceManager
from .rag import CharacterRAG
from .llm import generate_response, generate_push_message

BANNER = r"""
 _____ _                                    _     _       _     _
/  ___| |                                  | |   (_)     | |   | |
\ `--.| |_ _ __ __ _ _ __   __ _  ___ _ __| |    _  __ _| |__ | |_ ___
 `--. \ __| '__/ _` | '_ \ / _` |/ _ \ '__| |   | |/ _` | '_ \| __/ __|
/\__/ / |_| | | (_| | | | | (_| |  __/ |  | |___| | (_| | | | | |_\__ \
\____/ \__|_|  \__,_|_| |_|\__, |\___|_|  \_____/_|\__, |_| |_|\__|___/
                             __/ |                   __/ |
                            |___/                   |___/
        ~ The Upside Down is listening ~
"""

DIM = "\033[2m"
BOLD = "\033[1m"
RED = "\033[31m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
GREEN = "\033[32m"
RESET = "\033[0m"
FLICKER = "\033[5m"


def _letter_print(character_name: str, text: str, delay: float = 0.07):
    """Print response one letter at a time, like the light board."""
    sys.stdout.write(f"\n  {YELLOW}{BOLD}{character_name}:{RESET} ")
    sys.stdout.flush()
    for ch in text:
        sys.stdout.write(f"{FLICKER}{RED}{ch}{RESET}")
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\n\n")
    sys.stdout.flush()


def _show_presence(names: list[str]):
    """Show who is currently in the Upside Down."""
    display = [CHARACTERS[n].display_name for n in names]
    print(f"  {DIM}In the Upside Down: {', '.join(display)}{RESET}")


def _announce_shifts(before: set[str], after: set[str]):
    """Announce characters arriving and departing."""
    arrived = after - before
    departed = before - after
    for name in departed:
        print(f"  {DIM}* {CHARACTERS[name].display_name} has faded into the darkness *{RESET}")
    for name in arrived:
        print(f"  {DIM}* {CHARACTERS[name].display_name} has entered the Upside Down *{RESET}")


MAX_HISTORY = 10  # Keep last N exchanges for context


class PushMessageThread:
    """Background thread that sends unprompted character messages."""

    def __init__(self, presence, rag, history):
        self._presence = presence
        self._rag = rag
        self._history = history
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._busy = threading.Lock()  # held while generating a response
        self._thread = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()

    def is_generating(self):
        """Check if a push message is currently being generated."""
        return self._busy.locked()

    def _loop(self):
        # Initial delay before first push
        wait = random.randint(config.PUSH_MIN_INTERVAL_SEC, config.PUSH_MAX_INTERVAL_SEC)
        if self._stop.wait(wait):
            return

        while not self._stop.is_set():
            try:
                with self._busy:
                    who = self._presence.who_is_here()
                    if not who:
                        continue
                    name = random.choice(who)
                    character = CHARACTERS[name]
                    rag_context = self._rag.get_character_context(name, "unprompted")

                    with self._lock:
                        hist_copy = list(self._history)

                    text = generate_push_message(character, rag_context, hist_copy)

                    # Clear current input line, print message, reshow prompt
                    sys.stdout.write(f"\r\033[K")  # clear line
                    sys.stdout.write(f"  {DIM}* The lights flicker... *{RESET}\n")
                    sys.stdout.flush()
                    _letter_print(character.display_name, text)

                    with self._lock:
                        self._history.append({"role": "assistant", "content": f"[{character.display_name} unprompted]: {text}"})

                    sys.stdout.write(f"  {CYAN}>{RESET} ")
                    sys.stdout.flush()

            except Exception:
                pass  # Don't crash the background thread

            wait = random.randint(config.PUSH_MIN_INTERVAL_SEC, config.PUSH_MAX_INTERVAL_SEC)
            if self._stop.wait(wait):
                return


def run():
    print(f"{RED}{BANNER}{RESET}")
    print(f"  {DIM}Initializing the Upside Down...{RESET}")

    presence = PresenceManager()
    rag = CharacterRAG()
    rag.load_character_data()

    print(f"  {GREEN}Connection established.{RESET}\n")
    _show_presence(presence.who_is_here())
    print(f"\n  {DIM}Type a message to communicate through the lights.{RESET}")
    print(f"  {DIM}Press Ctrl+C to sever the connection.{RESET}\n")

    history: list[dict] = []

    pusher = PushMessageThread(presence, rag, history)
    pusher.start()

    while True:
        try:
            before = set(presence.who_is_here())
            user_text = input(f"  {CYAN}>{RESET} ").strip()

            if not user_text:
                continue

            # Pick who responds (this also triggers maybe_shift)
            character = presence.pick_responder(user_text)

            # Announce any presence changes
            after = set(presence.who_is_here())
            _announce_shifts(before, after)

            # Check if user asked for someone absent
            absent_name = None
            msg_lower = user_text.lower()
            for name, char in CHARACTERS.items():
                if (name in msg_lower or char.display_name.lower() in msg_lower) and not presence.is_present(name):
                    absent_name = char.display_name
                    break

            # Get RAG context
            rag_context = rag.get_character_context(character.name, user_text)

            # Generate response with conversation history
            response_text = generate_response(
                character=character,
                user_message=user_text,
                rag_context=rag_context,
                present_names=[CHARACTERS[n].display_name for n in presence.who_is_here()],
                absent_character_name=absent_name,
                history=history,
            )

            # Track conversation history
            history.append({"role": "user", "content": user_text})
            history.append({"role": "assistant", "content": response_text})
            # Trim to last N exchanges
            if len(history) > MAX_HISTORY * 2:
                history = history[-(MAX_HISTORY * 2):]

            # Print letter-by-letter
            _letter_print(character.display_name, response_text)

        except (KeyboardInterrupt, EOFError):
            pusher.stop()
            print(f"\n\n  {DIM}* The lights go dark. Connection severed. *{RESET}\n")
            break
