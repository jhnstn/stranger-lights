"""Quick test script - sends a UDP message to the engine."""

import json
import socket
import sys
import time

HOST = "127.0.0.1"
PORT = 4000

text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Is anyone there"

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
payload = json.dumps({"text": text, "timestamp": int(time.time())})
sock.sendto(payload.encode("utf-8"), (HOST, PORT))

sock.settimeout(15.0)
try:
    data, _ = sock.recvfrom(4096)
    response = json.loads(data.decode("utf-8"))
    print(f"[{response['character']}]: {response['text']}")
except socket.timeout:
    print("[no response - the Upside Down is silent]")
finally:
    sock.close()
