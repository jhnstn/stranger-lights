"""Reference implementation for the ESP32-S3 board listener.

This is a Python reference showing the UDP protocol the ESP32 firmware
should implement. The actual ESP32 code will be in C/MicroPython.

Protocol:
    Listens on UDP port 4001
    Expects JSON: {"text": "HELLO", "character": "will", "timestamp": 1234567890}
    Lights up each letter in 'text' sequentially on the alphabet board.
"""

import json
import socket
import time

LISTEN_PORT = 4001
LETTER_DELAY_SEC = 0.5  # Time each letter stays lit
WORD_PAUSE_SEC = 1.0    # Pause between words


def light_up_letter(letter: str):
    """Stub: activate the LED under this letter on the board.

    On the real ESP32, this would:
    1. Map the letter to a GPIO pin or LED index
    2. Turn on that LED
    3. Wait LETTER_DELAY_SEC
    4. Turn it off
    """
    print(f"  * {letter} *", flush=True)


def display_message(text: str, character: str):
    """Display a message on the board, one letter at a time."""
    print(f"\n[{character}] is communicating...\n")

    for char in text:
        if char == " ":
            time.sleep(WORD_PAUSE_SEC)
        elif char.isalpha():
            light_up_letter(char)
            time.sleep(LETTER_DELAY_SEC)


if __name__ == "__main__":
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", LISTEN_PORT))
    print(f"Board listener on port {LISTEN_PORT}")
    print("Waiting for messages from the Upside Down...\n")

    while True:
        try:
            data, addr = sock.recvfrom(4096)
            msg = json.loads(data.decode("utf-8"))
            display_message(msg.get("text", ""), msg.get("character", "unknown"))
        except (json.JSONDecodeError, KeyError):
            pass
        except KeyboardInterrupt:
            break

    sock.close()
