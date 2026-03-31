"""UDP server - main entry point for the Upside Down engine."""

import json
import logging
import socket
import time

from . import config
from .characters import CHARACTERS
from .presence import PresenceManager
from .rag import CharacterRAG
from .llm import generate_response

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("upside_down")


def run():
    presence = PresenceManager()
    rag = CharacterRAG()

    log.info("Loading character data into vector store...")
    rag.load_character_data()
    log.info("Character data loaded.")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((config.LISTEN_HOST, config.LISTEN_PORT))
    log.info("Listening on %s:%d", config.LISTEN_HOST, config.LISTEN_PORT)
    log.info("Board target: %s:%d", config.BOARD_HOST, config.BOARD_PORT)
    log.info("Characters in the Upside Down: %s", presence.who_is_here())

    while True:
        try:
            data, addr = sock.recvfrom(4096)
            msg = json.loads(data.decode("utf-8"))
            user_text = msg.get("text", "").strip()

            if not user_text:
                continue

            log.info("Received from %s: %s", addr, user_text)

            # Pick who responds
            character = presence.pick_responder(user_text)
            log.info("Characters present: %s", presence.who_is_here())
            log.info("%s will respond", character.display_name)

            # Check if user asked for someone who isn't here
            absent_name = None
            msg_lower = user_text.lower()
            for name, char in CHARACTERS.items():
                if (name in msg_lower or char.display_name.lower() in msg_lower) and not presence.is_present(name):
                    absent_name = char.display_name
                    break

            # Get RAG context
            rag_context = rag.get_character_context(character.name, user_text)

            # Generate response
            response_text = generate_response(
                character=character,
                user_message=user_text,
                rag_context=rag_context,
                present_names=[CHARACTERS[n].display_name for n in presence.who_is_here()],
                absent_character_name=absent_name,
            )

            log.info("%s says: %s", character.display_name, response_text)

            # Send to board
            board_msg = json.dumps({
                "text": response_text,
                "character": character.name,
                "timestamp": int(time.time()),
            })
            sock.sendto(board_msg.encode("utf-8"), (config.BOARD_HOST, config.BOARD_PORT))

            # Also send back to the sender (so Pi/CLI can see the response)
            sock.sendto(board_msg.encode("utf-8"), addr)

        except json.JSONDecodeError:
            log.warning("Invalid JSON from %s", addr)
        except Exception:
            log.exception("Error processing message")
