
from ollama import Client as OllamaClient
from qdrant_client import QdrantClient

ollama = OllamaClient(host="http://127.0.0.1:11434")
qdrant = QdrantClient(url="http://127.0.0.1:6333")

COLLECTION = "support_knowledge"

test_cases = [
    {
        "ticket": "Power BI refresh failed because login credentials expired.",
        "expected": "powerbi_refresh_credentials.md",
    },
    {
        "ticket": "Microsoft Fabric pipeline failed because the source file is missing.",
        "expected": "fabric_pipeline_failure.md",
    },
    {
        "ticket": "My laptop battery is not charging.",
        "expected": None,
    },
]


def retrieve(ticket: str):
    vector = ollama.embed(
        model="embeddinggemma:latest",
        input=ticket,
    ).embeddings[0]

    return qdrant.query_points(
        collection_name=COLLECTION,
        query=vector,
        limit=2,
        with_payload=True,
    ).points


for case in test_cases:
    print(f"\nTicket: {case['ticket']}")

    results = retrieve(case["ticket"])

    for result in results:
        print(
            f"  {result.payload['source']}: "
            f"{result.score:.4f}"
        )

    top_source = (
        results[0].payload["source"] if results else None
    )

    if case["expected"] is None:
        print("Expected: No relevant knowledge — inspect scores")
    else:
        print(
            "Top document correct:",
            top_source == case["expected"]
        )
