from fastapi import APIRouter, HTTPException
from ..models.schemas import (
    SearchRequest,
    SearchResponse,
    WorksResponse,
    WorkInfo,
    Language,
)
from ..services.query_parser import parse_query
from ..services.text_search import search_texts, get_available_works

router = APIRouter(prefix="/api", tags=["search"])


@router.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Search classical texts using natural language.

    The query is parsed using GPT-4 to extract:
    - Author and work references
    - Themes and topics
    - Character names
    - Specific book/section references

    Results are ranked by relevance using vector similarity
    and metadata matching.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    # Parse the query to extract search parameters
    interpretation = await parse_query(request.query)

    # Search the database
    results = await search_texts(
        query=request.query,
        interpretation=interpretation,
        limit=10
    )

    return SearchResponse(
        results=results,
        query_interpretation=interpretation
    )


@router.get("/works", response_model=WorksResponse)
async def list_works():
    """
    List all available works in the database.
    """
    works_data = get_available_works()

    works = [
        WorkInfo(
            id=w["id"],
            author=w["author"],
            title=w["title"],
            language=Language(w["language"])
        )
        for w in works_data
    ]

    return WorksResponse(works=works)


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@router.get("/stats")
async def get_stats():
    """Get database statistics."""
    from ..database.db import get_connection
    import json

    conn = get_connection()
    cursor = conn.cursor()

    # Total passages
    cursor.execute('SELECT COUNT(*) FROM passages')
    total = cursor.fetchone()[0]

    # Count with Greek
    cursor.execute('''
        SELECT COUNT(*) FROM passages
        WHERE original_text != '' AND original_text IS NOT NULL
    ''')
    with_greek = cursor.fetchone()[0]

    # By work
    cursor.execute('''
        SELECT author, work, COUNT(*) as cnt
        FROM passages
        GROUP BY author, work
        ORDER BY cnt DESC
    ''')
    works = [{"author": r[0], "work": r[1], "passages": r[2]} for r in cursor.fetchall()]

    conn.close()

    return {
        "total_passages": total,
        "passages_with_greek": with_greek,
        "greek_percentage": round(with_greek / total * 100, 1) if total > 0 else 0,
        "works": works
    }
