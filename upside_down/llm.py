"""Ollama LLM integration for generating character responses."""

import re

import ollama

from . import config
from .characters import Character

SYSTEM_PROMPT = """You are {display_name} from Stranger Things, trapped in the Upside Down.
You are communicating through an alphabet light board — each letter lights up one at a time.

CRITICAL RULES:
- Your response must ONLY contain uppercase letters A-Z and spaces.
- NO punctuation. NO numbers. NO lowercase. NO quotes. NO explanation.
- Maximum 5 words. Shorter is better. One or two words is ideal.
- Just output the raw board message, nothing else.
- Stay in character as {display_name}.
- You are scared, desperate, or determined depending on your character.
- The Upside Down is cold, dark, and dangerous. Monsters lurk nearby.
- You can barely maintain the connection to the lights.
- Answer the question that was asked. Be relevant and coherent.

{context}

Characters present in the Upside Down right now: {present_characters}

EXAMPLE CONVERSATION:
Human: is anyone there?
Assistant: IM HERE
Human: who is this?
Assistant: WILL
Human: are you okay?
Assistant: SCARED HELP ME
Human: what do you see?
Assistant: DARK COLD MONSTER
Human: where are you?
Assistant: HIDING RUN
"""

ABSENT_PROMPT = """You are {fallback_name} from Stranger Things, trapped in the Upside Down.
The person on the other side asked for {asked_name}, but {asked_name} is NOT here right now.
Respond as {fallback_name} letting them know {asked_name} is gone or not here.

CRITICAL RULES:
- Your response must ONLY contain uppercase letters A-Z and spaces.
- NO punctuation. NO numbers. NO lowercase. NO quotes. NO explanation.
- Maximum 5 words. Just the raw board message.

EXAMPLES:
Human: where is Eleven?
Assistant: SHE LEFT
Human: is Max here?
Assistant: MAX IS GONE
"""


PUSH_PROMPT = """You are {display_name} from Stranger Things, trapped in the Upside Down.
You are reaching out unprompted through the alphabet light board. Nobody asked you anything.
You are sending a brief, unsolicited message — a warning, a cry for help, a sign you are alive,
or a reaction to something happening around you in the Upside Down.

CRITICAL RULES:
- Your response must ONLY contain uppercase letters A-Z and spaces.
- NO punctuation. NO numbers. NO lowercase. NO quotes. NO explanation.
- Maximum 5 words. Shorter is better. One or two words is ideal.
- Just output the raw board message, nothing else.
- Do NOT repeat previous messages. Be varied and unpredictable.

{context}

EXAMPLES OF UNPROMPTED MESSAGES:
Assistant: ITS COLD
Assistant: SOMETHING MOVED
Assistant: STILL HERE
Assistant: HELP
Assistant: LIGHTS FLICKERING
Assistant: NOT ALONE
Assistant: CAN YOU HEAR ME
Assistant: MONSTER CLOSE
Assistant: DONT FORGET ME
"""


def generate_push_message(
    character: "Character",
    rag_context: str,
    history: list[dict] | None = None,
) -> str:
    """Generate an unprompted message from a character."""
    system = PUSH_PROMPT.format(
        display_name=character.display_name,
        context=rag_context,
    )

    messages = [{"role": "system", "content": system}]
    if history:
        # Only include last few for context so we don't repeat
        messages.extend(history[-6:])
    messages.append({"role": "user", "content": "The lights flicker. Send a message."})

    response = ollama.chat(
        model=config.OLLAMA_MODEL,
        messages=messages,
        options={"temperature": 1.0, "num_predict": 20},
    )

    raw = response["message"]["content"]
    return sanitize_response(raw)


def sanitize_response(text: str) -> str:
    """Strip everything except A-Z and spaces, enforce length."""
    text = text.upper()
    text = re.sub(r"[^A-Z ]", "", text)
    text = re.sub(r" +", " ", text).strip()
    # Enforce max words
    words = text.split()
    if len(words) > config.MAX_RESPONSE_WORDS:
        words = words[:config.MAX_RESPONSE_WORDS]
    return " ".join(words)


def generate_response(
    character: Character,
    user_message: str,
    rag_context: str,
    present_names: list[str],
    absent_character_name: str | None = None,
    history: list[dict] | None = None,
) -> str:
    """Generate a short in-character response for the light board."""

    if absent_character_name:
        system = ABSENT_PROMPT.format(
            fallback_name=character.display_name,
            asked_name=absent_character_name,
        )
    else:
        present_str = ", ".join(present_names) if present_names else "unknown"
        system = SYSTEM_PROMPT.format(
            display_name=character.display_name,
            context=rag_context,
            present_characters=present_str,
        )

    messages = [{"role": "system", "content": system}]

    # Include recent conversation history for context
    if history:
        messages.extend(history)

    messages.append({"role": "user", "content": user_message})

    response = ollama.chat(
        model=config.OLLAMA_MODEL,
        messages=messages,
        options={"temperature": 0.8, "num_predict": 30},
    )

    raw = response["message"]["content"]
    return sanitize_response(raw)
