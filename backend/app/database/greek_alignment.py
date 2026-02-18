"""
Greek text alignment pipeline using Open Greek and Latin / Scaife Viewer.

Fetches original Greek text and aligns with existing English translations.
"""

import asyncio
import re
import httpx
from typing import Optional
from dataclasses import dataclass

# CTS URN mappings for our texts
# Format: urn:cts:greekLit:{author}.{work}.{edition}
TEXT_URNS = {
    ("Homer", "Iliad"): {
        "greek": "urn:cts:greekLit:tlg0012.tlg001.perseus-grc2",
        "english": "urn:cts:greekLit:tlg0012.tlg001.perseus-eng2",
    },
    ("Homer", "Odyssey"): {
        "greek": "urn:cts:greekLit:tlg0012.tlg002.perseus-grc2",
        "english": "urn:cts:greekLit:tlg0012.tlg002.perseus-eng2",
    },
    ("Plato", "Republic"): {
        "greek": "urn:cts:greekLit:tlg0059.tlg030.perseus-grc2",
        "english": "urn:cts:greekLit:tlg0059.tlg030.perseus-eng1",
    },
    ("Plato", "Apology"): {
        "greek": "urn:cts:greekLit:tlg0059.tlg002.perseus-grc1",
        "english": "urn:cts:greekLit:tlg0059.tlg002.perseus-eng1",
    },
    ("Plato", "Symposium"): {
        "greek": "urn:cts:greekLit:tlg0059.tlg011.perseus-grc1",
        "english": "urn:cts:greekLit:tlg0059.tlg011.perseus-eng1",
    },
    ("Marcus Aurelius", "Meditations"): {
        "greek": "urn:cts:greekLit:tlg0562.tlg001.perseus-grc1",
        "english": "urn:cts:greekLit:tlg0562.tlg001.perseus-eng1",
    },
}

# Scaife/Perseus CTS API endpoint
CTS_API_BASE = "https://scaife-cts.perseus.org/api/cts"

# GitHub raw content for First1KGreek
GITHUB_RAW_BASE = "https://raw.githubusercontent.com/OpenGreekAndLatin/First1KGreek/master/data"


@dataclass
class AlignedPassage:
    book: str
    section: str
    greek: str
    english: str


async def fetch_cts_passage(urn: str, reference: str) -> Optional[str]:
    """
    Fetch a passage from the CTS API.

    Args:
        urn: The CTS URN for the text edition
        reference: The passage reference (e.g., "1.1-1.50")

    Returns:
        The passage text, or None if not found
    """
    full_urn = f"{urn}:{reference}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                CTS_API_BASE,
                params={
                    "request": "GetPassage",
                    "urn": full_urn
                }
            )
            response.raise_for_status()

            # Parse the XML response to extract text
            text = extract_text_from_cts_response(response.text)
            return text

        except Exception as e:
            print(f"    Error fetching {full_urn}: {e}")
            return None


def extract_text_from_cts_response(xml_text: str) -> str:
    """
    Extract plain text from CTS API XML response.
    """
    # Find the actual passage content between <passage> tags
    match = re.search(r'<passage>(.*?)</passage>', xml_text, re.DOTALL)
    if match:
        text = match.group(1)
    else:
        text = xml_text

    # Remove XML tags but preserve structure
    # First, handle line elements
    text = re.sub(r'<l[^>]*n="(\d+)"[^>]*>', '', text)
    text = re.sub(r'</l>', '\n', text)

    # Handle milestone markers
    text = re.sub(r'<milestone[^>]*/>', '', text)

    # Remove all other tags
    text = re.sub(r'<[^>]+>', '', text)

    # Remove CTS metadata lines
    text = re.sub(r'GetPassage\s*', '', text)
    text = re.sub(r'urn:cts:[^\s]+\s*', '', text)

    # Clean up whitespace
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    text = '\n'.join(lines)
    text = re.sub(r'  +', ' ', text)

    return text.strip()


def normalize_book_reference(book_label: str) -> str:
    """
    Normalize book labels to numeric format.
    "BOOK I" -> "1", "BOOK XIV" -> "14", etc.
    """
    # Roman numeral mapping
    roman_map = {
        'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5,
        'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10,
        'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15,
        'XVI': 16, 'XVII': 17, 'XVIII': 18, 'XIX': 19, 'XX': 20,
        'XXI': 21, 'XXII': 22, 'XXIII': 23, 'XXIV': 24
    }

    # Extract roman numeral from book label
    match = re.search(r'BOOK\s+([IVXLC]+)', book_label.upper())
    if match:
        roman = match.group(1)
        return str(roman_map.get(roman, roman))

    # Already numeric
    match = re.search(r'(\d+)', book_label)
    if match:
        return match.group(1)

    return book_label


async def fetch_greek_for_book(author: str, work: str, book: str) -> Optional[str]:
    """
    Fetch the Greek text for an entire book.
    """
    key = (author, work)
    if key not in TEXT_URNS:
        return None

    urn = TEXT_URNS[key]["greek"]
    book_num = normalize_book_reference(book)

    # Fetch the entire book
    text = await fetch_cts_passage(urn, book_num)
    return text


async def fetch_all_books_greek(author: str, work: str) -> Optional[str]:
    """
    Fetch Greek text for all books of a work.
    """
    key = (author, work)
    if key not in TEXT_URNS:
        return None

    urn = TEXT_URNS[key]["greek"]

    # Number of books for each work
    book_counts = {
        ("Homer", "Iliad"): 24,
        ("Homer", "Odyssey"): 24,
        ("Plato", "Republic"): 10,
        ("Plato", "Apology"): 1,  # Uses Stephanus pagination
        ("Plato", "Symposium"): 1,  # Uses Stephanus pagination
        ("Marcus Aurelius", "Meditations"): 12,
    }

    num_books = book_counts.get(key, 1)
    all_text = []

    for book_num in range(1, num_books + 1):
        text = await fetch_cts_passage(urn, str(book_num))
        if text:
            all_text.append(f"[Book {book_num}]\n{text}")
        await asyncio.sleep(0.2)  # Rate limiting

    return "\n\n".join(all_text) if all_text else None


async def update_passages_with_greek():
    """
    Update existing passages with Greek original text where available.
    """
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

    from dotenv import load_dotenv
    load_dotenv()

    from app.database.db import get_connection

    conn = get_connection()
    cursor = conn.cursor()

    print("=" * 60)
    print("Greek Text Alignment Pipeline")
    print("=" * 60)

    # Process each work
    for (author, work), urns in TEXT_URNS.items():
        print(f"\nProcessing: {author} - {work}")

        # Count passages for this work
        cursor.execute("""
            SELECT COUNT(*) FROM passages
            WHERE author = ? AND work = ?
        """, (author, work))
        passage_count = cursor.fetchone()[0]

        if passage_count == 0:
            print(f"  No passages found")
            continue

        print(f"  Found {passage_count} passages")
        print(f"  Fetching all Greek books...")

        # Fetch all Greek text for the work
        greek_text = await fetch_all_books_greek(author, work)

        if not greek_text:
            print(f"  Could not fetch Greek text")
            continue

        print(f"  Fetched {len(greek_text)} characters of Greek")

        # Split Greek text into chunks matching passage count
        greek_chunks = chunk_greek_text(greek_text, passage_count)

        # Get all passage IDs
        cursor.execute("""
            SELECT id FROM passages
            WHERE author = ? AND work = ?
            ORDER BY id
        """, (author, work))

        passage_ids = [row[0] for row in cursor.fetchall()]

        # Update passages with Greek chunks
        updated = 0
        for pid, greek_chunk in zip(passage_ids, greek_chunks):
            if greek_chunk.strip():
                cursor.execute("""
                    UPDATE passages SET original_text = ?
                    WHERE id = ?
                """, (greek_chunk.strip(), pid))
                updated += 1

        conn.commit()
        print(f"  Updated {updated} passages with Greek text")

    conn.close()
    print("\n" + "=" * 60)
    print("Greek alignment complete!")
    print("=" * 60)


def chunk_greek_text(text: str, num_chunks: int) -> list[str]:
    """
    Split Greek text into approximately equal chunks.
    Tries to break at sentence boundaries.
    """
    if num_chunks <= 0:
        return []

    if num_chunks == 1:
        return [text]

    # Split by sentences (Greek uses · and . as sentence endings)
    sentences = re.split(r'(?<=[.·;])\s+', text)

    if len(sentences) <= num_chunks:
        # Fewer sentences than chunks, just return sentences
        chunks = sentences + [''] * (num_chunks - len(sentences))
        return chunks

    # Distribute sentences across chunks
    sentences_per_chunk = len(sentences) / num_chunks
    chunks = []
    current_chunk = []
    current_count = 0

    for i, sentence in enumerate(sentences):
        current_chunk.append(sentence)
        current_count += 1

        # Check if we should start a new chunk
        expected_chunks_so_far = (i + 1) / sentences_per_chunk
        if len(chunks) < expected_chunks_so_far and current_chunk:
            chunks.append(' '.join(current_chunk))
            current_chunk = []

    # Don't forget the last chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))

    # Pad or trim to exact number
    while len(chunks) < num_chunks:
        chunks.append('')

    return chunks[:num_chunks]


async def test_cts_connection():
    """Test that we can connect to the CTS API."""
    print("Testing CTS API connection...")

    # Try fetching a small passage
    test_urn = "urn:cts:greekLit:tlg0012.tlg001.perseus-grc2"
    test_ref = "1.1-1.10"

    text = await fetch_cts_passage(test_urn, test_ref)

    if text:
        print(f"Success! Fetched {len(text)} characters")
        print(f"Preview: {text[:200]}...")
        return True
    else:
        print("Failed to fetch test passage")
        return False


async def main():
    """Main entry point."""
    # First test the connection
    if not await test_cts_connection():
        print("\nCTS API connection failed. Trying alternative approach...")
        # Could fall back to GitHub raw files here
        return

    print()
    await update_passages_with_greek()


if __name__ == "__main__":
    asyncio.run(main())
