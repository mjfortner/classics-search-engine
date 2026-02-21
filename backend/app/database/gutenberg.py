"""
Project Gutenberg text ingestion pipeline.
Downloads, chunks, enriches, and indexes texts from Project Gutenberg.
"""

import asyncio
import re
import httpx
from typing import Optional
from dataclasses import dataclass

# Known texts with metadata
GUTENBERG_TEXTS = {
    "2199": {
        "title": "Iliad",
        "author": "Homer",
        "translator": "Samuel Butler",
        "language": "greek",
        "year_composed": -750,
        "genre": "epic",
        "url": "https://www.gutenberg.org/cache/epub/2199/pg2199.txt"
    },
    "1727": {
        "title": "Odyssey",
        "author": "Homer",
        "translator": "Samuel Butler",
        "language": "greek",
        "year_composed": -725,
        "genre": "epic",
        "url": "https://www.gutenberg.org/cache/epub/1727/pg1727.txt"
    },
    "2680": {
        "title": "Meditations",
        "author": "Marcus Aurelius",
        "translator": "George Long",
        "language": "greek",
        "year_composed": 180,
        "genre": "philosophy",
        "url": "https://www.gutenberg.org/cache/epub/2680/pg2680.txt"
    },
    "1497": {
        "title": "Republic",
        "author": "Plato",
        "translator": "Benjamin Jowett",
        "language": "greek",
        "year_composed": -375,
        "genre": "philosophy",
        "url": "https://www.gutenberg.org/cache/epub/1497/pg1497.txt"
    },
    "3296": {
        "title": "Apology",
        "author": "Plato",
        "translator": "Benjamin Jowett",
        "language": "greek",
        "year_composed": -399,
        "genre": "philosophy",
        "url": "https://www.gutenberg.org/cache/epub/3296/pg3296.txt"
    },
    "1656": {
        "title": "Symposium",
        "author": "Plato",
        "translator": "Benjamin Jowett",
        "language": "greek",
        "year_composed": -385,
        "genre": "philosophy",
        "url": "https://www.gutenberg.org/cache/epub/1656/pg1656.txt"
    },
    "1232": {
        "title": "The Prince",
        "author": "Niccolo Machiavelli",
        "translator": "W. K. Marriott",
        "language": "latin",
        "year_composed": 1513,
        "genre": "philosophy",
        "url": "https://www.gutenberg.org/cache/epub/1232/pg1232.txt"
    },
    "3600": {
        "title": "Essays",
        "author": "Michel de Montaigne",
        "translator": "Charles Cotton",
        "language": "latin",
        "year_composed": 1580,
        "genre": "essay",
        "url": "https://www.gutenberg.org/cache/epub/3600/pg3600.txt"
    },
    "17611": {
        "title": "Summa Theologica (Prima Pars)",
        "author": "Thomas Aquinas",
        "translator": "Fathers of the English Dominican Province",
        "language": "latin",
        "year_composed": 1274,
        "genre": "philosophy",
        "url": "https://www.gutenberg.org/cache/epub/17611/pg17611.txt"
    },
}

# Author context for embedding enrichment (philosophical schools, traditions, etc.)
AUTHOR_CONTEXT = {
    "Homer": "ancient Greek epic poet, foundational Western literature",
    "Marcus Aurelius": "Roman Emperor, Stoic philosopher, Stoicism",
    "Plato": "ancient Greek philosopher, Socratic dialogues, Western philosophy",
    "Niccolo Machiavelli": "Renaissance political philosopher, realpolitik",
    "Michel de Montaigne": "French Renaissance essayist, skepticism, humanism",
    "Thomas Aquinas": "Medieval scholastic philosopher, Catholic theology, Aristotelianism",
    "Seneca": "Roman Stoic philosopher, Stoicism",
    "Epictetus": "Greek Stoic philosopher, Stoicism",
    "Aristotle": "ancient Greek philosopher, logic, ethics, metaphysics",
    "Cicero": "Roman statesman, orator, Stoic and Academic philosophy",
    "Virgil": "Roman poet, Latin epic poetry",
    "Ovid": "Roman poet, mythology, transformation",
    "Herodotus": "ancient Greek historian, Father of History",
    "Thucydides": "ancient Greek historian, political realism",
    "Plutarch": "Greek biographer, moral philosophy",
    "Augustine": "Christian theologian, Church Father, Neoplatonism",
}

# Character lists for known works
KNOWN_CHARACTERS = {
    "Iliad": ["Achilles", "Hector", "Agamemnon", "Patroclus", "Priam", "Helen",
              "Paris", "Menelaus", "Ajax", "Odysseus", "Diomedes", "Nestor",
              "Andromache", "Hecuba", "Briseis", "Chryseis", "Zeus", "Athena",
              "Apollo", "Aphrodite", "Ares", "Hera", "Thetis", "Hermes"],
    "Odyssey": ["Odysseus", "Penelope", "Telemachus", "Athena", "Poseidon",
                "Calypso", "Circe", "Polyphemus", "Nausicaa", "Alcinous",
                "Menelaus", "Helen", "Nestor", "Eumaeus", "Eurycleia",
                "Antinous", "Eurymachus", "Zeus", "Hermes", "Tiresias"],
    "Republic": ["Socrates", "Glaucon", "Adeimantus", "Thrasymachus", "Polemarchus",
                 "Cephalus"],
    "Apology": ["Socrates", "Meletus"],
    "Symposium": ["Socrates", "Alcibiades", "Aristophanes", "Agathon", "Phaedrus",
                  "Pausanias", "Eryximachus", "Diotima"],
    "Meditations": ["Marcus Aurelius"],
    "The Prince": ["Cesare Borgia", "Pope Alexander VI", "Louis XII", "Ferdinand"],
    "Essays": ["Montaigne"],
    "Summa Theologica (Prima Pars)": ["God", "Aristotle", "Augustine", "Dionysius", "Boethius"],
}

# Theme patterns for extraction
THEME_PATTERNS = {
    "death": r"\b(death|die|dying|dead|mortality|mortal|grave|tomb|funeral|perish)\b",
    "honor": r"\b(honor|glory|fame|renown|noble|virtue|dignity)\b",
    "war": r"\b(war|battle|fight|combat|sword|spear|shield|armor|warrior|army)\b",
    "love": r"\b(love|beloved|desire|passion|heart|affection)\b",
    "fate": r"\b(fate|destiny|doom|fortune|gods|divine|oracle)\b",
    "grief": r"\b(grief|sorrow|weep|tears|mourn|lament|woe)\b",
    "courage": r"\b(courage|brave|bold|fearless|valor|daring)\b",
    "wisdom": r"\b(wisdom|wise|knowledge|truth|reason|understand|philosophy)\b",
    "justice": r"\b(justice|just|righteous|law|fair|judgment)\b",
    "friendship": r"\b(friend|companion|comrade|ally|bond|loyalty)\b",
    "anger": r"\b(anger|wrath|rage|fury|indignation)\b",
    "suffering": r"\b(suffer|pain|agony|torment|hardship|adversity|endure)\b",
    "virtue": r"\b(virtue|good|excellence|character|moral|ethics)\b",
    "power": r"\b(power|rule|king|tyrant|authority|command|dominion)\b",
    "nature": r"\b(nature|natural|universe|cosmos|world|earth)\b",
    "soul": r"\b(soul|spirit|mind|psyche|inner|self)\b",
    "beauty": r"\b(beauty|beautiful|fair|lovely|grace)\b",
    "truth": r"\b(truth|true|false|lie|deceive|honest)\b",
    "home": r"\b(home|homeland|return|native|house|family)\b",
    "sea": r"\b(sea|ocean|wave|ship|sail|voyage|shore)\b",
    "god": r"\b(god|divine|deity|creator|almighty|lord|providence)\b",
    "faith": r"\b(faith|belief|believe|sacred|holy|religion|theological)\b",
    "sin": r"\b(sin|sinful|evil|wicked|transgression|guilt)\b",
    "grace": r"\b(grace|salvation|redemption|mercy|forgiveness)\b",
    "reason": r"\b(reason|rational|intellect|argument|logic|demonstration)\b",
}


@dataclass
class Chunk:
    text: str
    book: Optional[str]
    section: Optional[str]
    themes: list[str]
    characters: list[str]


async def fetch_gutenberg_text(gutenberg_id: str) -> str:
    """Download text from Project Gutenberg."""
    if gutenberg_id not in GUTENBERG_TEXTS:
        raise ValueError(f"Unknown Gutenberg ID: {gutenberg_id}")

    url = GUTENBERG_TEXTS[gutenberg_id]["url"]

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text


def strip_gutenberg_boilerplate(text: str, work_title: str = "") -> str:
    """Remove Project Gutenberg header and footer."""
    # Find start of actual content
    start_markers = [
        "*** START OF THIS PROJECT GUTENBERG",
        "*** START OF THE PROJECT GUTENBERG",
        "*END*THE SMALL PRINT",
    ]

    start_idx = 0
    for marker in start_markers:
        idx = text.find(marker)
        if idx != -1:
            # Find the end of the marker line
            end_of_line = text.find("\n", idx)
            if end_of_line != -1:
                start_idx = end_of_line + 1
                break

    # Skip past any "Produced by" preamble and editorial notes
    # Look for multiple newlines followed by actual content
    remaining = text[start_idx:]

    # Work-specific content markers
    content_markers = {
        "Summa Theologica": "QUESTION 1",
        "default": None
    }

    marker_key = next((k for k in content_markers if k in work_title), "default")
    content_start = content_markers.get(marker_key)

    if content_start:
        content_idx = remaining.find(content_start)
        if content_idx != -1:
            start_idx = start_idx + content_idx

    # Find end of actual content
    end_markers = [
        "*** END OF THIS PROJECT GUTENBERG",
        "*** END OF THE PROJECT GUTENBERG",
        "End of Project Gutenberg",
        "End of the Project Gutenberg",
    ]

    end_idx = len(text)
    for marker in end_markers:
        idx = text.find(marker)
        if idx != -1:
            end_idx = idx
            break

    return text[start_idx:end_idx].strip()


def extract_book_structure(text: str, work_title: str) -> list[tuple[str, str]]:
    """
    Extract book/chapter structure from text.
    Returns list of (book_label, content) tuples.
    """
    # Different patterns for different works
    if work_title in ["Iliad", "Odyssey"]:
        # Pattern: BOOK I, BOOK II, etc.
        pattern = r'\n(BOOK [IVXLC]+)\n'
    elif work_title == "Republic":
        # Pattern: BOOK I, BOOK II
        pattern = r'\n(BOOK [IVXLC]+)\n'
    elif work_title == "Meditations":
        # Pattern: BOOK ONE, BOOK TWO or THE FIRST BOOK, etc.
        pattern = r'\n((?:THE )?(?:FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|TENTH|ELEVENTH|TWELFTH) BOOK|BOOK (?:ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|EIGHT|NINE|TEN|ELEVEN|TWELVE|[IVXLC]+))\n'
    elif work_title == "The Prince":
        # Pattern: CHAPTER I, CHAPTER II
        pattern = r'\n(CHAPTER [IVXLC]+[^\n]*)\n'
    elif work_title == "Essays":
        # Pattern: CHAPTER or essay titles
        pattern = r'\n(CHAPTER [IVXLC]+[^\n]*)\n'
    elif "Summa Theologica" in work_title:
        # Pattern: QUESTION 1, QUESTION 2, etc.
        pattern = r'\n(QUESTION [0-9]+[^\n]*)\n'
    else:
        # Generic chapter pattern
        pattern = r'\n((?:BOOK|CHAPTER|PART) [IVXLC0-9]+[^\n]*)\n'

    parts = re.split(pattern, text, flags=re.IGNORECASE)

    if len(parts) <= 1:
        # No structure found, treat as single unit
        return [("1", text)]

    # Pair up labels with content
    result = []
    # First part is intro/preface
    if parts[0].strip():
        result.append(("Preface", parts[0].strip()))

    # Rest are alternating label/content
    for i in range(1, len(parts) - 1, 2):
        label = parts[i].strip()
        content = parts[i + 1].strip() if i + 1 < len(parts) else ""
        if content:
            result.append((label, content))

    return result


def chunk_text(text: str, target_size: int = 200, overlap: int = 30) -> list[str]:
    """
    Split text into chunks of approximately target_size words.
    Respects paragraph boundaries where possible.
    """
    # Split into paragraphs
    paragraphs = re.split(r'\n\s*\n', text)
    paragraphs = [p.strip() for p in paragraphs if p.strip()]

    chunks = []
    current_chunk = []
    current_size = 0

    for para in paragraphs:
        para_words = len(para.split())

        # If single paragraph is too long, split it
        if para_words > target_size * 1.5:
            # Finish current chunk
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
                current_size = 0

            # Split long paragraph by sentences
            sentences = re.split(r'(?<=[.!?])\s+', para)
            for sent in sentences:
                sent_words = len(sent.split())
                if current_size + sent_words > target_size:
                    if current_chunk:
                        chunks.append(" ".join(current_chunk))
                    current_chunk = [sent]
                    current_size = sent_words
                else:
                    current_chunk.append(sent)
                    current_size += sent_words

        elif current_size + para_words > target_size:
            # Start new chunk
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            current_chunk = [para]
            current_size = para_words

        else:
            current_chunk.append(para)
            current_size += para_words

    # Don't forget the last chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    # Filter out very short chunks (< 50 words) by merging with previous
    filtered = []
    for chunk in chunks:
        if len(chunk.split()) < 50 and filtered:
            filtered[-1] = filtered[-1] + " " + chunk
        else:
            filtered.append(chunk)

    return filtered


def extract_themes(text: str) -> list[str]:
    """Extract themes from text using pattern matching."""
    text_lower = text.lower()
    themes = []

    for theme, pattern in THEME_PATTERNS.items():
        if re.search(pattern, text_lower):
            themes.append(theme)

    return themes[:5]  # Limit to top 5 themes


def extract_characters(text: str, work_title: str) -> list[str]:
    """Extract character names from text."""
    known = KNOWN_CHARACTERS.get(work_title, [])
    found = []

    for char in known:
        if char.lower() in text.lower():
            found.append(char)

    return found[:5]  # Limit to 5 characters per passage


def process_book(
    book_label: str,
    book_content: str,
    work_title: str
) -> list[Chunk]:
    """Process a single book/chapter into chunks."""
    chunks = chunk_text(book_content)
    result = []

    for i, chunk_text_content in enumerate(chunks, 1):
        themes = extract_themes(chunk_text_content)
        characters = extract_characters(chunk_text_content, work_title)

        result.append(Chunk(
            text=chunk_text_content,
            book=book_label,
            section=str(i),
            themes=themes if themes else ["general"],
            characters=characters
        ))

    return result


async def ingest_gutenberg_text(gutenberg_id: str, clear_existing: bool = False):
    """
    Full ingestion pipeline for a Gutenberg text.
    """
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

    from dotenv import load_dotenv
    load_dotenv()

    from app.database.db import init_db, insert_passage, get_connection, get_passage_count
    from app.services.query_parser import get_embedding

    metadata = GUTENBERG_TEXTS[gutenberg_id]
    print(f"\nIngesting: {metadata['author']} - {metadata['title']}")
    print(f"Translator: {metadata['translator']}")

    # Initialize database
    init_db()

    # Check if already ingested
    if not clear_existing:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM passages WHERE author = ? AND work = ?",
            (metadata['author'], metadata['title'])
        )
        existing = cursor.fetchone()[0]
        conn.close()

        if existing > 0:
            print(f"  Already have {existing} passages from this work. Skipping.")
            return {"skipped": True, "existing": existing}

    # Download text
    print("  Downloading...")
    raw_text = await fetch_gutenberg_text(gutenberg_id)

    # Clean
    print("  Cleaning...")
    clean_text = strip_gutenberg_boilerplate(raw_text, metadata['title'])

    # Extract structure
    print("  Extracting structure...")
    books = extract_book_structure(clean_text, metadata['title'])
    print(f"  Found {len(books)} sections")

    # Process into chunks
    print("  Chunking...")
    all_chunks = []
    for book_label, book_content in books:
        chunks = process_book(book_label, book_content, metadata['title'])
        all_chunks.extend(chunks)

    print(f"  Created {len(all_chunks)} passages")

    # Generate embeddings and insert
    print("  Generating embeddings and inserting...")
    inserted = 0

    for i, chunk in enumerate(all_chunks):
        if (i + 1) % 20 == 0:
            print(f"    Progress: {i + 1}/{len(all_chunks)}")

        # Generate embedding with author/work context for better semantic matching
        author_context = AUTHOR_CONTEXT.get(metadata['author'], metadata['author'])
        embed_text = f"{metadata['author']}, {author_context}, {metadata['title']}: {chunk.text}"
        try:
            embedding = await get_embedding(embed_text)
        except Exception as e:
            print(f"    Warning: Failed to get embedding for chunk {i}: {e}")
            embedding = None

        # Insert passage
        insert_passage(
            author=metadata['author'],
            work=metadata['title'],
            book=chunk.book,
            section=chunk.section,
            original_text="",  # No original Greek/Latin for translations
            translation=chunk.text,
            language=metadata['language'],
            themes=chunk.themes,
            characters=chunk.characters,
            embedding=embedding
        )
        inserted += 1

        # Rate limiting for OpenAI API
        await asyncio.sleep(0.05)

    total = get_passage_count()
    print(f"  Done! Inserted {inserted} passages. Total in database: {total}")

    return {"inserted": inserted, "total": total}


async def ingest_all_texts():
    """Ingest all known Gutenberg texts."""
    print("=" * 60)
    print("Project Gutenberg Ingestion Pipeline")
    print("=" * 60)

    results = {}
    for gutenberg_id in GUTENBERG_TEXTS:
        try:
            result = await ingest_gutenberg_text(gutenberg_id)
            results[gutenberg_id] = result
        except Exception as e:
            print(f"  Error ingesting {gutenberg_id}: {e}")
            results[gutenberg_id] = {"error": str(e)}

    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    for gid, result in results.items():
        title = GUTENBERG_TEXTS[gid]['title']
        if "error" in result:
            print(f"  {title}: ERROR - {result['error']}")
        elif result.get("skipped"):
            print(f"  {title}: Skipped (already have {result['existing']} passages)")
        else:
            print(f"  {title}: Inserted {result['inserted']} passages")

    return results


if __name__ == "__main__":
    asyncio.run(ingest_all_texts())
