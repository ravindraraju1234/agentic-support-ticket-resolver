
from ollama import Client as OllamaClient
from qdrant_client import QdrantClient

COLLECTION = "support_knowledge"

ollama = OllamaClient(host="http://127.0.0.1:11434")
qdrant = QdrantClient(url="http://127.0.0.1:6333")


def search_knowledge(query: str):
    # Convert the user's question into a vector
    response = ollama.embed(
        model="embeddinggemma:latest",
        input=query,
    )
    query_vector = response.embeddings[0]

    # Find the closest vectors in Qdrant
    results = qdrant.query_points(
        collection_name=COLLECTION,
        query=query_vector,
        limit=3,
        with_payload=True,
    ).points

    for match in results:
        print(f"\nSource: {match.payload['source']}")
        print(f"Similarity score: {match.score:.4f}")
        print(f"Content:\n{match.payload['text']}")


if __name__ == "__main__":
    search_knowledge(
        "My Power BI scheduled refresh stopped working "
        "because the data source login expired."
    )
