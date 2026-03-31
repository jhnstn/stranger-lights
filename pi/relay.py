"""Simple UDP relay for the Raspberry Pi.

This script is a reference/starting point. It sends transcribed text
from Whisper to the Upside Down engine running on the MacBook.

Usage:
    python relay.py

Expects your existing Whisper pipeline to call send_to_upside_down()
with the transcribed text, or you can type manually for testing.
"""

import json
import socket
import time

# Point this at the MacBook running the Upside Down engine
ENGINE_HOST = "192.168.1.50"  # Change to your MacBook's IP
ENGINE_PORT = 4000


def send_to_upside_down(text: str, sock: socket.socket | None = None):
    """Send a transcribed message to the Upside Down engine."""
    close_after = False
    if sock is None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        close_after = True

    payload = json.dumps({"text": text, "timestamp": int(time.time())})
    sock.sendto(payload.encode("utf-8"), (ENGINE_HOST, ENGINE_PORT))

    # Wait for response (with timeout)
    sock.settimeout(10.0)
    try:
        data, _ = sock.recvfrom(4096)
        response = json.loads(data.decode("utf-8"))
        print(f"[{response.get('character', '???')}]: {response.get('text', '')}")
    except socket.timeout:
        print("[silence from the Upside Down]")
    finally:
        if close_after:
            sock.close()


if __name__ == "__main__":
    print("=== Stranger Lights - Pi Relay ===")
    print(f"Sending to {ENGINE_HOST}:{ENGINE_PORT}")
    print("Type a message (or 'quit' to exit):\n")

    while True:
        try:
            text = input("> ").strip()
            if text.lower() == "quit":
                break
            if text:
                send_to_upside_down(text)
        except (KeyboardInterrupt, EOFError):
            break

    print("\nConnection lost to the Upside Down...")
