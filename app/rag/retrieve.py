from __future__ import annotations

from dataclasses import dataclass
from typing import List

import chromadb
from sentence_transformers import SentenceTransformer

from app.rag.ingest import RetrievedChunk, _get_embedder


@dataclass
class QueryResult:
    id: str
    text: str
    score: float
    metadata: dict


def is_index_present(chroma_path: str, collection_name: str) -> bool:
    client = chromadb.PersistentClient(path=chroma_path)
    try:
        collection = client.get_collection(collection_name)
    except Exception:
        return False
    try:
        count = collection.count()
        return count > 0
    except Exception:
        return False


def query_collection(
    query_text: str,
    chroma_path: str,
    collection_name: str,
    top_k: int = 5,
) -> List[QueryResult]:
    client = chromadb.PersistentClient(path=chroma_path)
    try:
        collection = client.get_collection(collection_name)
    except Exception as e:
        raise FileNotFoundError("Collection not found") from e

    embedder: SentenceTransformer = _get_embedder()
    q_emb = embedder.encode([query_text], convert_to_numpy=True).tolist()

    res = collection.query(query_embeddings=q_emb, n_results=top_k, include=["documents", "metadatas", "distances"])

    results: List[QueryResult] = []
    if res and res.get("ids"):
        ids = res["ids"][0]
        docs = res.get("documents", [[""]])[0]
        metas = res.get("metadatas", [[{}]])[0]
        dists = res.get("distances", [[0.0]])[0]
        for i in range(len(ids)):
            results.append(
                QueryResult(
                    id=ids[i],
                    text=docs[i],
                    score=float(dists[i]),
                    metadata=metas[i] or {},
                )
            )
    return results 