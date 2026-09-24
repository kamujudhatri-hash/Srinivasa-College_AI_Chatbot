import os
import json
import faiss
from .embeddings import create_embeddings


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INDEX_PATH = os.path.join(
    BASE_DIR, "data", "faiss_index", "college.index"
)

METADATA_PATH = os.path.join(
    BASE_DIR, "data", "faiss_index", "metadata.json"
)

index = faiss.read_index(INDEX_PATH)

with open(METADATA_PATH, "r", encoding="utf-8") as f:
    metadata = json.load(f)


def retrieve_documents(query: str, top_k: int = 3):

    query_embedding = create_embeddings([query])

    distances, indices = index.search(
        query_embedding.astype("float32"),
        top_k
    )

    results = []

    for distance, idx in zip(distances[0], indices[0]):

        if idx < 0 or idx >= len(metadata):
            continue

        item = metadata[idx]

        results.append({
            "text": item["text"],
            "source": item.get("source", "Unknown"),
            "page": item.get("page", 0),
            "score": float(distance)
        })

    return results