"""Configuration for the Upside Down engine."""

# Network
LISTEN_HOST = "0.0.0.0"
LISTEN_PORT = 4000  # Receives messages from the Pi

BOARD_HOST = "192.168.1.100"  # ESP32 IP - change to your board's address
BOARD_PORT = 4001

# Ollama
OLLAMA_MODEL = "llama3.1:8b"
OLLAMA_EMBED_MODEL = "nomic-embed-text"
OLLAMA_HOST = "http://localhost:11434"

# Presence system
MIN_PRESENT = 1
MAX_PRESENT = 3
PRESENCE_SHIFT_INTERVAL_SEC = 300  # Characters drift in/out every 5 minutes

# Response
MAX_RESPONSE_WORDS = 5

# Push messages (unprompted character messages)
PUSH_MIN_INTERVAL_SEC = 45   # Minimum seconds between push messages
PUSH_MAX_INTERVAL_SEC = 120  # Maximum seconds between push messages

# ChromaDB
CHROMA_PERSIST_DIR = ".chroma_db"
CHROMA_COLLECTION = "stranger_things_characters"
