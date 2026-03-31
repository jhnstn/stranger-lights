"""RAG system using ChromaDB + Ollama embeddings for character context retrieval."""

import os
from pathlib import Path

import chromadb
import ollama

from . import config


class CharacterRAG:
    def __init__(self):
        self.client = chromadb.Client(chromadb.Settings(
            persist_directory=config.CHROMA_PERSIST_DIR,
            anonymized_telemetry=False,
        ))
        self.collection = self.client.get_or_create_collection(
            name=config.CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
        self._loaded = False

    def load_character_data(self):
        """Load all character markdown files into the vector store."""
        if self._loaded and self.collection.count() > 0:
            return

        data_dir = Path(__file__).parent / "character_data"
        documents = []
        metadatas = []
        ids = []

        for md_file in sorted(data_dir.glob("*.md")):
            character_name = md_file.stem
            content = md_file.read_text()

            # Split into sections for more granular retrieval
            sections = content.split("\n## ")
            for i, section in enumerate(sections):
                section = section.strip()
                if not section:
                    continue
                doc_id = f"{character_name}_{i}"
                documents.append(section)
                metadatas.append({"character": character_name})
                ids.append(doc_id)

        if not documents:
            return

        # Generate embeddings via Ollama and upsert
        embeddings = self._get_embeddings(documents)
        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        self._loaded = True

    def _get_embeddings(self, texts: list[str]) -> list[list[float]]:
        """Get embeddings from Ollama."""
        embeddings = []
        for text in texts:
            response = ollama.embed(model=config.OLLAMA_EMBED_MODEL, input=text)
            embeddings.append(response["embeddings"][0])
        return embeddings

    def get_character_context(self, character_name: str, user_message: str, n_results: int = 3) -> str:
        """Retrieve relevant context for a character given a user message."""
        self.load_character_data()

        query_embedding = self._get_embeddings([user_message])
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where={"character": character_name},
        )

        if not results["documents"] or not results["documents"][0]:
            return ""

        return "\n\n".join(results["documents"][0])
