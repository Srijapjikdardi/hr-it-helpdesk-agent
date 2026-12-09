"""RAG: embed policy chunks locally (fastembed) and search them in Postgres (pgvector)."""
import json

import psycopg

from .config import EMBED_MODEL, READONLY_DATABASE_URL, TOP_K

_model = None


def _get_model():
    global _model
    if _model is None:
        from fastembed import TextEmbedding  # downloads ~130 MB model on first use

        _model = TextEmbedding(EMBED_MODEL)
    return _model


def embed_passages(texts: list[str]) -> list[list[float]]:
    return [v.tolist() for v in _get_model().passage_embed(texts)]


def embed_query(text: str) -> list[float]:
    return next(iter(_get_model().query_embed(text))).tolist()


def to_pgvector(vec: list[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in vec) + "]"


def search_policies(query: str, k: int = TOP_K) -> list[dict]:
    """Return the k most similar policy chunks with their source and score."""
    vec = to_pgvector(embed_query(query))
    sql = """
        SELECT source, section, content, 1 - (embedding <=> %s::vector) AS score
        FROM policy_chunks
        ORDER BY embedding <=> %s::vector
        LIMIT %s
    """
    with psycopg.connect(READONLY_DATABASE_URL) as conn:
        rows = conn.execute(sql, (vec, vec, k)).fetchall()
    return [
        {"source": s, "section": sec, "score": round(float(score), 3), "text": content}
        for s, sec, content, score in rows
    ]


def search_policies_json(query: str) -> str:
    return json.dumps(search_policies(query), ensure_ascii=False)
