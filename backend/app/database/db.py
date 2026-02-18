import sqlite3
import json
import struct
from pathlib import Path
from typing import Optional
import numpy as np

DATABASE_PATH = Path(__file__).parent.parent.parent / "classics.db"


def serialize_embedding(embedding: list[float]) -> bytes:
    """Serialize a list of floats to bytes for storage."""
    return struct.pack(f"{len(embedding)}f", *embedding)


def deserialize_embedding(data: bytes) -> list[float]:
    """Deserialize bytes back to a list of floats."""
    n = len(data) // 4
    return list(struct.unpack(f"{n}f", data))


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Calculate cosine similarity between two vectors."""
    a_arr = np.array(a)
    b_arr = np.array(b)
    dot = np.dot(a_arr, b_arr)
    norm_a = np.linalg.norm(a_arr)
    norm_b = np.linalg.norm(b_arr)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot / (norm_a * norm_b))


def get_connection() -> sqlite3.Connection:
    """Get a database connection."""
    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database schema."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS passages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            work TEXT NOT NULL,
            book TEXT,
            section TEXT,
            original_text TEXT NOT NULL,
            translation TEXT NOT NULL,
            language TEXT NOT NULL CHECK(language IN ('greek', 'latin')),
            themes TEXT DEFAULT '[]',
            characters TEXT DEFAULT '[]',
            embedding BLOB
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_author ON passages(author)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_work ON passages(work)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_language ON passages(language)
    """)

    conn.commit()
    conn.close()


def insert_passage(
    author: str,
    work: str,
    book: Optional[str],
    section: Optional[str],
    original_text: str,
    translation: str,
    language: str,
    themes: list[str],
    characters: list[str],
    embedding: Optional[list[float]] = None
) -> int:
    """Insert a new passage into the database."""
    conn = get_connection()
    cursor = conn.cursor()

    embedding_bytes = serialize_embedding(embedding) if embedding else None

    cursor.execute("""
        INSERT INTO passages (author, work, book, section, original_text, translation, language, themes, characters, embedding)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        author, work, book, section, original_text, translation, language,
        json.dumps(themes), json.dumps(characters), embedding_bytes
    ))

    passage_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return passage_id


def get_all_passages() -> list[dict]:
    """Get all passages from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM passages")
    rows = cursor.fetchall()
    conn.close()

    passages = []
    for row in rows:
        passage = dict(row)
        passage["themes"] = json.loads(passage["themes"])
        passage["characters"] = json.loads(passage["characters"])
        if passage["embedding"]:
            passage["embedding"] = deserialize_embedding(passage["embedding"])
        passages.append(passage)
    return passages


def search_passages(
    query_embedding: Optional[list[float]] = None,
    author: Optional[str] = None,
    work: Optional[str] = None,
    themes: Optional[list[str]] = None,
    characters: Optional[list[str]] = None,
    query_text: Optional[str] = None,
    limit: int = 10
) -> list[tuple[dict, float]]:
    """
    Search passages using vector similarity, metadata filtering, and keyword matching.
    Returns list of (passage, score) tuples.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Build query with filters
    query = "SELECT * FROM passages WHERE 1=1"
    params = []

    if author:
        query += " AND LOWER(author) LIKE LOWER(?)"
        params.append(f"%{author}%")

    if work:
        query += " AND LOWER(work) LIKE LOWER(?)"
        params.append(f"%{work}%")

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    # Extract keywords from query for text matching
    query_keywords = []
    if query_text:
        # Extract meaningful words (3+ chars, not common words)
        stop_words = {'the', 'and', 'for', 'that', 'with', 'from', 'this', 'about', 'passages', 'text'}
        query_keywords = [w.lower() for w in query_text.split() if len(w) >= 3 and w.lower() not in stop_words]

    # Add character names to keywords
    if characters:
        query_keywords.extend([c.lower() for c in characters])

    results = []
    for row in rows:
        passage = dict(row)
        passage["themes"] = json.loads(passage["themes"])
        passage["characters"] = json.loads(passage["characters"])

        score = 0.3  # Base score

        # Keyword matching in translation text (strong signal)
        if query_keywords:
            translation_lower = passage["translation"].lower()
            keyword_matches = sum(1 for kw in query_keywords if kw in translation_lower)
            if keyword_matches > 0:
                score += 0.3 * min(1.0, keyword_matches / len(query_keywords))

        # Theme matching from metadata
        if themes:
            passage_themes_lower = [t.lower() for t in passage["themes"]]
            theme_matches = sum(1 for t in themes if t.lower() in passage_themes_lower)
            if theme_matches > 0:
                score += 0.15 * (theme_matches / len(themes))

        # Character matching from metadata
        if characters:
            passage_chars_lower = [c.lower() for c in passage["characters"]]
            char_matches = sum(1 for c in characters if c.lower() in passage_chars_lower)
            if char_matches > 0:
                score += 0.15 * (char_matches / len(characters))

        # Vector similarity
        if query_embedding and passage["embedding"]:
            embedding = deserialize_embedding(passage["embedding"])
            similarity = cosine_similarity(query_embedding, embedding)
            # Blend: 40% metadata/keyword score, 60% semantic similarity
            score = 0.4 * score + 0.6 * max(0, similarity)

        results.append((passage, score))

    # Sort by score descending
    results.sort(key=lambda x: x[1], reverse=True)
    return results[:limit]


def clear_database():
    """Clear all passages from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM passages")
    conn.commit()
    conn.close()


def get_passage_count() -> int:
    """Get the number of passages in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM passages")
    count = cursor.fetchone()[0]
    conn.close()
    return count
