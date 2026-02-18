import httpx
from typing import Optional
import re

SCAIFE_BASE_URL = "https://scaife.perseus.org/library"
PERSEUS_API_URL = "https://scaife-cts.perseus.org/api/cts"


async def fetch_passage_from_perseus(urn: str) -> Optional[dict]:
    """
    Fetch a passage from the Perseus Digital Library using CTS URN.

    URN format: urn:cts:greekLit:tlg0012.tlg001.perseus-grc2:1.1-1.10
    (Homer, Iliad, Greek, lines 1.1-1.10)
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get passage text
            params = {
                "request": "GetPassage",
                "urn": urn
            }
            response = await client.get(PERSEUS_API_URL, params=params)
            response.raise_for_status()

            # Parse TEI XML response
            text = parse_tei_response(response.text)
            if not text:
                return None

            return {
                "urn": urn,
                "text": text,
                "source": "Perseus Digital Library"
            }

    except Exception as e:
        print(f"Error fetching from Perseus: {e}")
        return None


def parse_tei_response(xml_text: str) -> Optional[str]:
    """
    Parse TEI XML response from Perseus CTS API.
    Extracts plain text from the response.
    """
    try:
        # Simple regex-based extraction (for MVP)
        # In production, use proper XML parsing

        # Remove XML tags but preserve line breaks
        text = re.sub(r'<milestone[^>]*/?>', '\n', xml_text)
        text = re.sub(r'<l[^>]*>', '', text)
        text = re.sub(r'</l>', '\n', text)
        text = re.sub(r'<[^>]+>', '', text)

        # Clean up whitespace
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(line for line in lines if line)

        return text.strip() if text.strip() else None

    except Exception as e:
        print(f"Error parsing TEI: {e}")
        return None


def build_urn(author_id: str, work_id: str, edition: str, passage: str) -> str:
    """
    Build a CTS URN for a passage.

    Examples:
    - Homer Iliad: urn:cts:greekLit:tlg0012.tlg001.perseus-grc2:1.1-1.10
    - Apollonius Argonautica: urn:cts:greekLit:tlg0001.tlg001.perseus-grc1:1.1-1.20
    """
    return f"urn:cts:greekLit:{author_id}.{work_id}.{edition}:{passage}"


# Known work identifiers for common texts
KNOWN_WORKS = {
    "homer_iliad": {
        "author_id": "tlg0012",
        "work_id": "tlg001",
        "editions": {
            "greek": "perseus-grc2",
            "english": "perseus-eng2"
        }
    },
    "homer_odyssey": {
        "author_id": "tlg0012",
        "work_id": "tlg002",
        "editions": {
            "greek": "perseus-grc2",
            "english": "perseus-eng1"
        }
    },
    "apollonius_argonautica": {
        "author_id": "tlg0001",
        "work_id": "tlg001",
        "editions": {
            "greek": "perseus-grc1",
            "english": "perseus-eng1"
        }
    }
}


async def get_work_info(work_key: str) -> Optional[dict]:
    """Get information about a known work."""
    return KNOWN_WORKS.get(work_key)


async def search_perseus_catalog(query: str) -> list[dict]:
    """
    Search the Perseus catalog for works matching a query.
    Returns list of work identifiers and metadata.
    """
    # For MVP, return empty - would integrate with Scaife catalog API
    return []
