import logging
import os
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from ollama import Client as OllamaClient
from qdrant_client import QdrantClient


LOG_FILE = Path(__file__).resolve().parents[2] / "mcp_server.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)

mcp = MCPServer("SupportKnowledgeServer")

OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://127.0.0.1:11434",
)

QDRANT_URL = os.getenv(
    "QDRANT_URL",
    "http://127.0.0.1:6333",
)

COLLECTION = "support_knowledge"
MIN_SCORE = 0.50  # Experimental threshold


@mcp.tool()
def search_knowledge(query: str) -> list[dict]:
    """Search troubleshooting documents for a support issue."""

    ollama = OllamaClient(host=OLLAMA_HOST)
    qdrant = QdrantClient(url=QDRANT_URL)

    vector = ollama.embed(
        model="embeddinggemma:latest",
        input=query,
    ).embeddings[0]
    
    logger.info("MCP search_knowledge called: %s", query)

    matches = qdrant.query_points(
        collection_name=COLLECTION,
        query=vector,
        limit=3,
        with_payload=True,
        score_threshold=MIN_SCORE,
    ).points

    logger.info("Qdrant returned %d matching documents", len(matches))

    return [
        {
            "source": match.payload.get("source", "unknown"),
            "score": round(match.score, 4),
            "text": match.payload.get("text", ""),
        }
        for match in matches
    ]


if __name__ == "__main__":
    mcp.run(transport="stdio")
