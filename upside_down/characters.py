"""Character definitions and metadata."""

from dataclasses import dataclass


@dataclass
class Character:
    name: str
    display_name: str
    keywords: list[str]  # Words in user message that make this character more likely to respond
    weight: float  # Base probability weight when randomly selecting

    def __hash__(self):
        return hash(self.name)


CHARACTERS = {
    "will": Character(
        name="will",
        display_name="Will Byers",
        keywords=["will", "byers", "boy", "castle", "hiding", "cold", "dark"],
        weight=1.5,  # Higher weight - he's the OG Upside Down resident
    ),
    "eleven": Character(
        name="eleven",
        display_name="Eleven",
        keywords=["eleven", "el", "girl", "powers", "lab", "papa", "gate", "telekinesis"],
        weight=1.3,
    ),
    "max": Character(
        name="max",
        display_name="Max Mayfield",
        keywords=["max", "mayfield", "skate", "billy", "vecna", "music", "california"],
        weight=1.0,
    ),
    "dustin": Character(
        name="dustin",
        display_name="Dustin Henderson",
        keywords=["dustin", "henderson", "nerd", "science", "radio", "cerebro", "dart"],
        weight=1.0,
    ),
    "mike": Character(
        name="mike",
        display_name="Mike Wheeler",
        keywords=["mike", "wheeler", "leader", "basement", "party", "campaign"],
        weight=0.9,
    ),
    "lucas": Character(
        name="lucas",
        display_name="Lucas Sinclair",
        keywords=["lucas", "sinclair", "slingshot", "scout", "wrist rocket"],
        weight=0.8,
    ),
    "joyce": Character(
        name="joyce",
        display_name="Joyce Byers",
        keywords=["joyce", "mom", "mother", "lights", "christmas", "alphabet"],
        weight=0.7,
    ),
    "hopper": Character(
        name="hopper",
        display_name="Jim Hopper",
        keywords=["hopper", "chief", "cop", "police", "cabin", "russia"],
        weight=0.8,
    ),
}
