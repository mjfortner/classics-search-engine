from typing import Optional
from ..database.db import search_passages, get_all_passages
from ..models.schemas import (
    SearchResult,
    Passage,
    Language,
    QueryInterpretation,
)
from .query_parser import get_embedding


async def search_texts(
    query: str,
    interpretation: QueryInterpretation,
    limit: int = 10
) -> list[SearchResult]:
    """
    Search for passages matching the query and interpretation.
    Uses both vector similarity and metadata filtering.
    """
    # Get embedding for semantic search
    query_embedding = await get_embedding(query)

    # Search with filters
    results = search_passages(
        query_embedding=query_embedding if query_embedding else None,
        author=interpretation.author,
        work=interpretation.work,
        themes=interpretation.themes,
        characters=interpretation.characters,
        query_text=query,
        limit=limit
    )

    search_results = []
    for passage_data, score in results:
        passage = Passage(
            original=passage_data["original_text"],
            translation=passage_data["translation"],
            citation=format_citation(
                passage_data["author"],
                passage_data["work"],
                passage_data.get("book"),
                passage_data.get("section")
            ),
            language=Language(passage_data["language"])
        )

        search_results.append(SearchResult(
            passage=passage,
            relevance_score=min(score, 1.0),
            themes=passage_data["themes"]
        ))

    return search_results


def format_citation(
    author: str,
    work: str,
    book: Optional[str] = None,
    section: Optional[str] = None
) -> str:
    """Format a citation in standard scholarly format."""
    citation = f"{author}, {work}"
    if book:
        citation += f" {book}"
        if section:
            citation += f".{section}"
    elif section:
        citation += f" {section}"
    return citation


async def get_related_passages(passage_id: int, limit: int = 3) -> list[SearchResult]:
    """
    Find passages related to a given passage based on themes and embedding similarity.
    """
    # This would be implemented with actual embedding similarity
    # For now, return empty list
    return []


def get_available_works() -> list[dict]:
    """Get list of unique works in the database."""
    passages = get_all_passages()
    works = {}

    for p in passages:
        key = f"{p['author']}:{p['work']}"
        if key not in works:
            works[key] = {
                "id": key,
                "author": p["author"],
                "title": p["work"],
                "language": p["language"],
            }

    return list(works.values())
