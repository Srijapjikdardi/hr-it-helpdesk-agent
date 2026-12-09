"""Load data/policies/*.md into the policy_chunks table.

Run: python -m helpdesk.ingest
"""
import psycopg

from .chunking import load_policy_chunks
from .config import DATABASE_URL, POLICY_DIR
from .rag import embed_passages, to_pgvector


def main() -> None:
    chunks = load_policy_chunks(POLICY_DIR)
    vectors = embed_passages([c.content for c in chunks])
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("TRUNCATE policy_chunks RESTART IDENTITY")
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO policy_chunks (source, section, content, embedding) VALUES (%s, %s, %s, %s::vector)",
                [(c.source, c.section, c.content, to_pgvector(v)) for c, v in zip(chunks, vectors)],
            )
    files = sorted({c.source for c in chunks})
    print(f"Ingested {len(chunks)} chunks from {len(files)} files: {', '.join(files)}")


if __name__ == "__main__":
    main()
