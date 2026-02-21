"""
Re-embed all passages with enriched context (author, philosophical school, work title).
This improves semantic search by baking scholarly context into the embeddings.
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv()

from app.database.db import get_connection, serialize_embedding
from app.database.gutenberg import AUTHOR_CONTEXT
from app.services.query_parser import get_embedding


def get_enriched_embed_text(author: str, work: str, passage_text: str) -> str:
    """
    Create enriched text for embedding that includes author context.
    This helps the embedding model understand scholarly associations
    (e.g., Marcus Aurelius -> Stoicism).
    """
    author_context = AUTHOR_CONTEXT.get(author, author)
    return f"{author}, {author_context}, {work}: {passage_text}"


async def reembed_all_passages():
    """Re-generate embeddings for all passages with enriched context."""
    print("=" * 60)
    print("Re-embedding passages with enriched context")
    print("=" * 60)

    conn = get_connection()
    cursor = conn.cursor()

    # Get all passages
    cursor.execute("SELECT id, author, work, translation FROM passages")
    passages = cursor.fetchall()
    total = len(passages)

    print(f"Found {total} passages to re-embed\n")

    updated = 0
    errors = 0

    for i, row in enumerate(passages):
        passage_id = row['id']
        author = row['author']
        work = row['work']
        translation = row['translation']

        # Progress update
        if (i + 1) % 50 == 0 or i == 0:
            print(f"Progress: {i + 1}/{total} ({100 * (i + 1) // total}%)")

        # Generate enriched embedding
        embed_text = get_enriched_embed_text(author, work, translation)

        try:
            embedding = await get_embedding(embed_text)

            if embedding:
                # Update the passage
                embedding_bytes = serialize_embedding(embedding)
                cursor.execute(
                    "UPDATE passages SET embedding = ? WHERE id = ?",
                    (embedding_bytes, passage_id)
                )
                updated += 1
            else:
                errors += 1
                print(f"  Warning: Empty embedding for passage {passage_id}")

        except Exception as e:
            errors += 1
            print(f"  Error on passage {passage_id}: {e}")

        # Rate limiting for OpenAI API
        await asyncio.sleep(0.05)

        # Commit every 100 passages
        if (i + 1) % 100 == 0:
            conn.commit()

    # Final commit
    conn.commit()
    conn.close()

    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"  Total passages: {total}")
    print(f"  Updated: {updated}")
    print(f"  Errors: {errors}")

    return {"total": total, "updated": updated, "errors": errors}


if __name__ == "__main__":
    asyncio.run(reembed_all_passages())
