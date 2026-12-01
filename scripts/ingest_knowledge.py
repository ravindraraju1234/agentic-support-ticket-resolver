
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from ollama import Client as OllamaClient
from qdrant_client import QdrantClient, models


# Configuration
COLLECTION = "support_knowledge"
KNOWLEDGE_DIR = Path("data/knowledge")

ollama = OllamaClient(host="http://127.0.0.1:11434")
qdrant = QdrantClient(url="http://127.0.0.1:6333")


def ingest_document(file_path: Path) -> None:
    # 1. Read the source document
    content = file_path.read_text(encoding="utf-8-sig")

    # 2. Generate a 768-dimensional embedding
    response = ollama.embed(
        model="embeddinggemma:latest",
        input=content,
    )
    vector = response.embeddings[0]

    if len(vector) != 768:
        raise ValueError(
            f"Expected 768 dimensions, got {len(vector)}"
        )

    # 3. Create a stable ID so rerunning updates the same point
    point_id = str(
        uuid5(NAMESPACE_URL, file_path.as_posix())
    )

    # 4. Store vector and document metadata in Qdrant
    qdrant.upsert(
        collection_name=COLLECTION,
        points=[
            models.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "source": file_path.name,
                    "text": content,
                    "category": "troubleshooting",
                },
            )
        ],
        wait=True,
    )

    print(f"Ingested: {file_path.name}")


if __name__ == "__main__":
    for document in sorted(KNOWLEDGE_DIR.glob("*.md")):
        ingest_document(document)

    print("Knowledge ingestion completed.")
