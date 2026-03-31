"""Manages which characters are currently in the Upside Down."""

import random
import time

from .characters import CHARACTERS, Character
from . import config


class PresenceManager:
    def __init__(self):
        self.present: set[str] = set()
        self.last_responder: str | None = None
        self.last_shift_time: float = 0.0
        self._initial_shift()

    def _initial_shift(self):
        """Populate the Upside Down with initial characters."""
        count = random.randint(config.MIN_PRESENT, config.MAX_PRESENT)
        # Will is almost always there at the start
        self.present.add("will")
        others = [k for k in CHARACTERS if k != "will"]
        extras = random.sample(others, min(count - 1, len(others)))
        self.present.update(extras)
        self.last_shift_time = time.time()

    def maybe_shift(self):
        """Randomly rotate characters in/out if enough time has passed."""
        now = time.time()
        if now - self.last_shift_time < config.PRESENCE_SHIFT_INTERVAL_SEC:
            return

        self.last_shift_time = now
        all_names = list(CHARACTERS.keys())

        # Maybe someone leaves (30% chance per present character)
        for name in list(self.present):
            if len(self.present) <= config.MIN_PRESENT:
                break
            if random.random() < 0.3:
                self.present.discard(name)

        # Maybe someone arrives (25% chance per absent character)
        for name in all_names:
            if len(self.present) >= config.MAX_PRESENT:
                break
            if name not in self.present and random.random() < 0.25:
                self.present.add(name)

        # Ensure minimum
        while len(self.present) < config.MIN_PRESENT:
            candidate = random.choice(all_names)
            self.present.add(candidate)

    def get_present_characters(self) -> list[Character]:
        """Return the Character objects for everyone currently present."""
        return [CHARACTERS[name] for name in self.present]

    def pick_responder(self, user_message: str) -> Character:
        """Choose which character responds to this message."""
        self.maybe_shift()
        msg_lower = user_message.lower()

        # 1. Check for direct address
        for name, char in CHARACTERS.items():
            if name in msg_lower or char.display_name.lower() in msg_lower:
                if name in self.present:
                    self.last_responder = name
                    return char
                else:
                    # Addressed character isn't here - someone else says so
                    present_list = list(self.present)
                    fallback_name = random.choice(present_list)
                    self.last_responder = fallback_name
                    return CHARACTERS[fallback_name]

        # 2. Keyword matching - score each present character
        scores: dict[str, float] = {}
        for name in self.present:
            char = CHARACTERS[name]
            score = char.weight
            for kw in char.keywords:
                if kw in msg_lower:
                    score += 2.0
            # Reduce score if they just responded (avoid same character twice)
            if name == self.last_responder:
                score *= 0.4
            scores[name] = score

        # 3. Weighted random selection
        names = list(scores.keys())
        weights = [scores[n] for n in names]
        chosen = random.choices(names, weights=weights, k=1)[0]
        self.last_responder = chosen
        return CHARACTERS[chosen]

    def is_present(self, name: str) -> bool:
        return name in self.present

    def who_is_here(self) -> list[str]:
        return list(self.present)
