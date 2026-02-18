import os
import json
from typing import Optional
from functools import lru_cache
from openai import OpenAI
from ..models.schemas import QueryInterpretation

client: Optional[OpenAI] = None

# Simple cache for embeddings to reduce API calls
_embedding_cache: dict[str, list[float]] = {}


def get_client() -> OpenAI:
    """Get or create OpenAI client."""
    global client
    if client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        client = OpenAI(api_key=api_key)
    return client


QUERY_PARSER_PROMPT = """You are a classical studies expert helping to parse natural language queries about Greek and Roman texts.

IMPORTANT: Only extract information that is EXPLICITLY stated in the query. Do NOT infer or assume:
- Do NOT assume an author or work based on a character name (e.g., "Aeneas" could be in the Iliad OR the Aeneid)
- Do NOT add themes unless the query mentions a topic
- Only include author/work if the user explicitly names them

Extract ONLY what is explicitly present:
- author: Only if the author is explicitly named
- work: Only if the work title is explicitly named (Iliad, Odyssey, Republic, etc.)
- themes: Only if the query mentions a topic/theme (e.g., "about death", "on courage")
- characters: Character names mentioned in the query
- book: Only if a specific book number is mentioned
- section: Only if specific section/line numbers are mentioned

Return ONLY valid JSON. Omit fields entirely if not explicitly in the query.

Examples:
Query: "Achilles"
Response: {"characters": ["Achilles"]}

Query: "Aeneas"
Response: {"characters": ["Aeneas"]}

Query: "Achilles in the Iliad"
Response: {"work": "Iliad", "characters": ["Achilles"]}

Query: "Achilles fighting Hector in the Iliad"
Response: {"work": "Iliad", "themes": ["combat"], "characters": ["Achilles", "Hector"]}

Query: "stoic passages about death"
Response: {"themes": ["stoicism", "death"]}

Query: "Hercules in the Argonautica"
Response: {"work": "Argonautica", "characters": ["Heracles"]}

Query: "Marcus Aurelius on adversity"
Response: {"author": "Marcus Aurelius", "themes": ["adversity"]}

Query: "Homer"
Response: {"author": "Homer"}

Query: "passages about courage"
Response: {"themes": ["courage"]}
"""


async def parse_query(query: str) -> QueryInterpretation:
    """
    Parse a natural language query using GPT-4 to extract structured search parameters.
    """
    try:
        openai_client = get_client()

        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": QUERY_PARSER_PROMPT},
                {"role": "user", "content": f"Query: {query}"}
            ],
            temperature=0.1,
            max_tokens=500
        )

        content = response.choices[0].message.content
        if not content:
            return QueryInterpretation()

        # Clean the response - remove markdown code blocks if present
        content = content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

        parsed = json.loads(content)
        return QueryInterpretation(**parsed)

    except Exception as e:
        print(f"Error parsing query: {e}")
        # Return empty interpretation on error
        return QueryInterpretation()


async def get_embedding(text: str) -> list[float]:
    """
    Get embedding vector for a text using OpenAI's embedding model.
    Uses in-memory cache to reduce API calls.
    """
    # Check cache first
    cache_key = text[:500]  # Use first 500 chars as key
    if cache_key in _embedding_cache:
        return _embedding_cache[cache_key]

    try:
        openai_client = get_client()

        response = openai_client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        embedding = response.data[0].embedding

        # Cache the result (limit cache size to 1000 entries)
        if len(_embedding_cache) < 1000:
            _embedding_cache[cache_key] = embedding

        return embedding

    except Exception as e:
        print(f"Error getting embedding: {e}")
        return []
