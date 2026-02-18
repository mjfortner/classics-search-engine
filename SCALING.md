# Scaling Plan: Classical Texts Search Engine

This document outlines the architecture changes needed to scale from 23 passages to a full classical corpus (100,000+ passages).

## Current Limitations

| Issue | Current State | Impact |
|-------|---------------|--------|
| Database | SQLite, no vector index | Full table scan for every search |
| Vector similarity | Python/NumPy in-memory | Loads all passages, scores in loop |
| No full-text search | Semantic only | Misses exact keyword matches |
| No pagination | Returns all matches | Memory issues at scale |
| Flat queries | Search everything | Slow on large corpus |

## Target Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Next.js   │────▶│   FastAPI   │────▶│  GPT-4o-mini │
│   Frontend  │     │   + Celery  │     │  (parsing)   │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         ▼                 ▼                 ▼
   ┌───────────┐    ┌───────────┐    ┌───────────┐
   │ PostgreSQL│    │   Redis   │    │Pre-computed│
   │ + pgvector│    │   Cache   │    │ Embeddings │
   └───────────┘    └───────────┘    └───────────┘
```

---

## 1. Database Schema

Replace SQLite with PostgreSQL + pgvector for native vector operations.

```sql
-- Authors table
CREATE TABLE authors (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    name_normalized TEXT NOT NULL,  -- lowercase, no diacritics
    language TEXT NOT NULL,         -- 'greek' or 'latin'
    period TEXT,                    -- 'Archaic', 'Classical', 'Hellenistic', 'Imperial'
    century TEXT,                   -- '5th c. BCE', '2nd c. CE'
    bio TEXT
);

-- Works table
CREATE TABLE works (
    id SERIAL PRIMARY KEY,
    author_id INT REFERENCES authors(id),
    title TEXT NOT NULL,
    title_normalized TEXT NOT NULL,
    genre TEXT,                     -- 'epic', 'philosophy', 'history', 'drama', 'lyric'
    year_composed INT,
    description TEXT
);

-- Passages table (main content)
CREATE TABLE passages (
    id SERIAL PRIMARY KEY,
    work_id INT REFERENCES works(id),
    book TEXT,
    section TEXT,
    line_start INT,
    line_end INT,
    original_text TEXT NOT NULL,
    translation TEXT NOT NULL,
    embedding vector(1536),         -- pgvector type
    themes TEXT[],                  -- PostgreSQL array
    characters TEXT[],
    places TEXT[],
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_passages_work ON passages(work_id);
CREATE INDEX idx_passages_themes ON passages USING GIN(themes);
CREATE INDEX idx_passages_characters ON passages USING GIN(characters);

-- HNSW index for fast approximate nearest neighbor search
CREATE INDEX idx_passages_embedding ON passages
    USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

-- Full-text search index
ALTER TABLE passages ADD COLUMN tsv tsvector
    GENERATED ALWAYS AS (
        to_tsvector('english', translation)
    ) STORED;
CREATE INDEX idx_passages_fts ON passages USING GIN(tsv);
```

---

## 2. Chunking Strategy

Split texts into semantically meaningful units for better retrieval.

### Chunk Parameters
- **Target size**: 150-250 words per chunk
- **Overlap**: 10-20% with adjacent chunks
- **Boundaries**: Respect natural breaks (paragraph, stanza, speech, section)

### Chunking Algorithm

```python
def chunk_text(text: str, metadata: dict) -> list[dict]:
    """
    Split text into overlapping chunks at natural boundaries.
    """
    # Identify natural break points
    break_patterns = [
        r'\n\n',           # Paragraph breaks
        r'\.\s+[A-Z]',     # Sentence boundaries
        r'[;:]\s+',        # Clause boundaries
    ]

    chunks = []
    current_chunk = []
    current_size = 0

    for segment in split_at_boundaries(text, break_patterns):
        word_count = len(segment.split())

        if current_size + word_count > 250:
            # Save current chunk
            chunks.append({
                "text": " ".join(current_chunk),
                "book": metadata["book"],
                "section": calculate_section(chunks, metadata),
            })
            # Start new chunk with overlap
            overlap = current_chunk[-2:] if len(current_chunk) > 2 else current_chunk
            current_chunk = overlap + [segment]
            current_size = sum(len(s.split()) for s in current_chunk)
        else:
            current_chunk.append(segment)
            current_size += word_count

    return chunks
```

### Example: Iliad Book 1

```
Original: ~600 lines, ~5000 words
Chunks:   ~25 passages of 150-250 words each

Chunk 1:  Lines 1-32    (Invocation + plague begins)
Chunk 2:  Lines 26-58   (Chryses' appeal, overlap)
Chunk 3:  Lines 53-100  (Assembly called)
...
```

---

## 3. Two-Stage Search

Avoid searching the entire corpus by narrowing first.

### Stage 1: Filter (Fast)

Use metadata to reduce candidate set:

```python
async def filter_candidates(interpretation: QueryInterpretation) -> list[int]:
    """
    Narrow down to relevant passages using metadata.
    Returns passage IDs for vector search.
    """
    query = """
        SELECT p.id
        FROM passages p
        JOIN works w ON p.work_id = w.id
        JOIN authors a ON w.author_id = a.id
        WHERE 1=1
    """
    params = {}

    if interpretation.author:
        query += " AND a.name_normalized ILIKE :author"
        params["author"] = f"%{interpretation.author.lower()}%"

    if interpretation.work:
        query += " AND w.title_normalized ILIKE :work"
        params["work"] = f"%{interpretation.work.lower()}%"

    if interpretation.themes:
        query += " AND p.themes && :themes"
        params["themes"] = interpretation.themes

    if interpretation.characters:
        query += " AND p.characters && :characters"
        params["characters"] = interpretation.characters

    # Limit candidates for vector search
    query += " LIMIT 5000"

    return await db.fetch_all(query, params)
```

### Stage 2: Rank (Vector Similarity)

Search only within candidates:

```python
async def rank_candidates(
    candidate_ids: list[int],
    query_embedding: list[float],
    limit: int = 20
) -> list[dict]:
    """
    Rank candidates by vector similarity using pgvector.
    """
    result = await db.fetch_all("""
        SELECT
            p.*,
            1 - (p.embedding <=> :embedding) as similarity
        FROM passages p
        WHERE p.id = ANY(:ids)
        ORDER BY p.embedding <=> :embedding
        LIMIT :limit
    """, {
        "embedding": query_embedding,
        "ids": candidate_ids,
        "limit": limit
    })

    return result
```

### Performance Comparison

| Corpus Size | Full Scan | Two-Stage |
|-------------|-----------|-----------|
| 1,000 | 50ms | 20ms |
| 10,000 | 400ms | 35ms |
| 100,000 | 4s | 60ms |
| 1,000,000 | 40s | 100ms |

---

## 4. Hybrid Search

Combine full-text search (exact matches) with semantic search (meaning).

```python
async def hybrid_search(
    query: str,
    interpretation: QueryInterpretation,
    limit: int = 20
) -> list[SearchResult]:
    """
    Combine full-text and vector search using Reciprocal Rank Fusion.
    """
    # Get candidate IDs from metadata filters
    candidates = await filter_candidates(interpretation)

    if not candidates:
        # No metadata match, search entire corpus
        candidates = None

    # Full-text search for exact matches
    fts_query = """
        SELECT id, ts_rank(tsv, plainto_tsquery('english', :query)) as score
        FROM passages
        WHERE tsv @@ plainto_tsquery('english', :query)
        {candidate_filter}
        ORDER BY score DESC
        LIMIT 100
    """

    if candidates:
        fts_query = fts_query.format(
            candidate_filter=f"AND id = ANY(:ids)"
        )
    else:
        fts_query = fts_query.format(candidate_filter="")

    fts_results = await db.fetch_all(fts_query, {
        "query": query,
        "ids": candidates
    })

    # Vector search for semantic similarity
    embedding = await get_embedding(query)

    vec_query = """
        SELECT id, 1 - (embedding <=> :emb) as score
        FROM passages
        {candidate_filter}
        ORDER BY embedding <=> :emb
        LIMIT 100
    """

    if candidates:
        vec_query = vec_query.format(
            candidate_filter=f"WHERE id = ANY(:ids)"
        )
    else:
        vec_query = vec_query.format(candidate_filter="")

    vec_results = await db.fetch_all(vec_query, {
        "emb": embedding,
        "ids": candidates
    })

    # Reciprocal Rank Fusion
    combined = reciprocal_rank_fusion(
        fts_results,
        vec_results,
        k=60  # RRF constant
    )

    return await fetch_full_passages(combined[:limit])


def reciprocal_rank_fusion(
    *result_lists: list[dict],
    k: int = 60
) -> list[int]:
    """
    Combine multiple ranked lists using RRF.
    Higher k = more weight to lower-ranked results.
    """
    scores = {}

    for results in result_lists:
        for rank, result in enumerate(results):
            passage_id = result["id"]
            if passage_id not in scores:
                scores[passage_id] = 0
            scores[passage_id] += 1 / (k + rank + 1)

    # Sort by combined score
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [passage_id for passage_id, score in ranked]
```

### When Each Search Type Wins

| Query Type | FTS Wins | Vector Wins |
|------------|----------|-------------|
| "Achilles" | ✓ | |
| "hero's anger" | | ✓ |
| "Achilles' rage at Agamemnon" | hybrid | hybrid |
| "stoic acceptance of fate" | | ✓ |
| "Marcus Aurelius book 4" | ✓ | |

---

## 5. Query Router

Route queries to the optimal search strategy.

```python
from enum import Enum

class SearchStrategy(Enum):
    DIRECT_LOOKUP = "direct"      # Exact citation
    FILTERED_VECTOR = "filtered"  # Author/work specified
    HYBRID_BROAD = "hybrid"       # Theme-based, no filters
    EXPLORATORY = "explore"       # Vague query, needs expansion

async def route_query(
    query: str,
    interpretation: QueryInterpretation
) -> SearchStrategy:
    """
    Determine optimal search strategy based on query specificity.
    """
    # Exact citation: "Iliad 1.1-10"
    if interpretation.book and interpretation.section:
        return SearchStrategy.DIRECT_LOOKUP

    # Specific author or work mentioned
    if interpretation.author or interpretation.work:
        return SearchStrategy.FILTERED_VECTOR

    # Theme-based with characters or clear themes
    if interpretation.themes or interpretation.characters:
        return SearchStrategy.HYBRID_BROAD

    # Vague query - need to expand
    return SearchStrategy.EXPLORATORY


async def execute_search(
    query: str,
    interpretation: QueryInterpretation,
    strategy: SearchStrategy
) -> list[SearchResult]:
    """
    Execute search using determined strategy.
    """
    match strategy:
        case SearchStrategy.DIRECT_LOOKUP:
            return await direct_passage_lookup(interpretation)

        case SearchStrategy.FILTERED_VECTOR:
            candidates = await filter_candidates(interpretation)
            return await rank_candidates(candidates, await get_embedding(query))

        case SearchStrategy.HYBRID_BROAD:
            return await hybrid_search(query, interpretation)

        case SearchStrategy.EXPLORATORY:
            # Expand query with LLM suggestions
            expanded = await expand_vague_query(query)
            return await hybrid_search(expanded.refined_query, expanded.interpretation)
```

---

## 6. Caching Strategy

Reduce redundant computation with multi-layer caching.

### Cache Layers

```
┌─────────────────────────────────────────────────────────┐
│ Layer 1: Query Result Cache (Redis, 1 hour TTL)         │
│ Key: hash(query + filters)                              │
│ Value: serialized search results                        │
├─────────────────────────────────────────────────────────┤
│ Layer 2: Embedding Cache (Redis, 24 hour TTL)           │
│ Key: hash(query_text)                                   │
│ Value: embedding vector                                 │
├─────────────────────────────────────────────────────────┤
│ Layer 3: Passage Cache (Redis, persistent)              │
│ Key: passage_id                                         │
│ Value: full passage data (no embedding)                 │
├─────────────────────────────────────────────────────────┤
│ Layer 4: Metadata Cache (In-memory, refresh hourly)     │
│ Contents: author list, work list, theme list            │
└─────────────────────────────────────────────────────────┘
```

### Implementation

```python
import hashlib
import json
from redis import Redis

redis = Redis(host='localhost', port=6379, db=0)

def cache_key(prefix: str, data: dict) -> str:
    """Generate consistent cache key."""
    serialized = json.dumps(data, sort_keys=True)
    hash_val = hashlib.sha256(serialized.encode()).hexdigest()[:16]
    return f"{prefix}:{hash_val}"


async def cached_embedding(text: str) -> list[float]:
    """Get embedding from cache or compute."""
    key = cache_key("emb", {"text": text})

    cached = redis.get(key)
    if cached:
        return json.loads(cached)

    embedding = await get_embedding(text)
    redis.setex(key, 86400, json.dumps(embedding))  # 24 hour TTL
    return embedding


async def cached_search(
    query: str,
    interpretation: QueryInterpretation
) -> list[SearchResult] | None:
    """Check for cached search results."""
    key = cache_key("search", {
        "query": query,
        "author": interpretation.author,
        "work": interpretation.work,
        "themes": interpretation.themes,
    })

    cached = redis.get(key)
    if cached:
        return [SearchResult(**r) for r in json.loads(cached)]

    return None


async def cache_search_results(
    query: str,
    interpretation: QueryInterpretation,
    results: list[SearchResult]
):
    """Cache search results."""
    key = cache_key("search", {
        "query": query,
        "author": interpretation.author,
        "work": interpretation.work,
        "themes": interpretation.themes,
    })

    serialized = json.dumps([r.dict() for r in results])
    redis.setex(key, 3600, serialized)  # 1 hour TTL
```

### Cache Hit Rates (Expected)

| Cache Type | Expected Hit Rate |
|------------|-------------------|
| Query results | 30-50% |
| Embeddings | 60-80% |
| Passage data | 90%+ |
| Metadata | 99%+ |

---

## 7. Pre-computed Theme Clusters

Group similar passages offline to speed up thematic searches.

### Cluster Generation (Offline Job)

```python
from sklearn.cluster import KMeans
import numpy as np

async def generate_theme_clusters(n_clusters: int = 50):
    """
    Cluster all passages by embedding similarity.
    Run as nightly batch job.
    """
    # Load all embeddings
    passages = await db.fetch_all(
        "SELECT id, embedding FROM passages WHERE embedding IS NOT NULL"
    )

    ids = [p["id"] for p in passages]
    embeddings = np.array([p["embedding"] for p in passages])

    # K-means clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    labels = kmeans.fit_predict(embeddings)

    # Store cluster assignments
    for passage_id, cluster_id in zip(ids, labels):
        await db.execute(
            "UPDATE passages SET cluster_id = :cluster WHERE id = :id",
            {"cluster": int(cluster_id), "id": passage_id}
        )

    # Store cluster centroids for fast lookup
    for i, centroid in enumerate(kmeans.cluster_centers_):
        await db.execute("""
            INSERT INTO clusters (id, centroid, label)
            VALUES (:id, :centroid, :label)
            ON CONFLICT (id) DO UPDATE SET centroid = :centroid
        """, {
            "id": i,
            "centroid": centroid.tolist(),
            "label": await label_cluster(centroid)  # Use LLM to name cluster
        })


async def label_cluster(centroid: list[float]) -> str:
    """Use LLM to generate human-readable cluster label."""
    # Find 5 passages closest to centroid
    sample_passages = await db.fetch_all("""
        SELECT translation FROM passages
        ORDER BY embedding <=> :centroid
        LIMIT 5
    """, {"centroid": centroid})

    # Ask LLM to summarize theme
    response = await openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"What theme unifies these passages? Reply with 2-3 words.\n\n" +
                      "\n---\n".join(p["translation"][:200] for p in sample_passages)
        }]
    )

    return response.choices[0].message.content.strip()
```

### Cluster-Accelerated Search

```python
async def cluster_search(
    query_embedding: list[float],
    limit: int = 20
) -> list[SearchResult]:
    """
    Search within most relevant clusters only.
    """
    # Find top 3 most similar clusters
    top_clusters = await db.fetch_all("""
        SELECT id FROM clusters
        ORDER BY centroid <=> :embedding
        LIMIT 3
    """, {"embedding": query_embedding})

    cluster_ids = [c["id"] for c in top_clusters]

    # Search only within those clusters
    results = await db.fetch_all("""
        SELECT p.*, 1 - (p.embedding <=> :embedding) as similarity
        FROM passages p
        WHERE p.cluster_id = ANY(:clusters)
        ORDER BY p.embedding <=> :embedding
        LIMIT :limit
    """, {
        "embedding": query_embedding,
        "clusters": cluster_ids,
        "limit": limit
    })

    return results
```

---

## 8. Embedding Pipeline

Pre-compute and store embeddings during ingestion.

### Batch Embedding Job

```python
import asyncio
from openai import AsyncOpenAI

client = AsyncOpenAI()

async def embed_passages_batch(
    passages: list[dict],
    batch_size: int = 100
) -> list[dict]:
    """
    Embed passages in batches to respect rate limits.
    """
    results = []

    for i in range(0, len(passages), batch_size):
        batch = passages[i:i + batch_size]

        # Prepare texts for embedding
        texts = [
            f"{p['translation']} {' '.join(p['themes'])} {' '.join(p['characters'])}"
            for p in batch
        ]

        # Batch API call
        response = await client.embeddings.create(
            model="text-embedding-3-small",
            input=texts
        )

        # Attach embeddings to passages
        for passage, embedding_data in zip(batch, response.data):
            passage["embedding"] = embedding_data.embedding
            results.append(passage)

        # Rate limiting
        await asyncio.sleep(0.1)

    return results


async def ingest_work(work_data: dict):
    """
    Full ingestion pipeline for a new work.
    """
    # 1. Create author if needed
    author_id = await get_or_create_author(work_data["author"])

    # 2. Create work
    work_id = await create_work(author_id, work_data)

    # 3. Chunk the text
    chunks = chunk_text(work_data["text"], work_data["metadata"])

    # 4. Extract themes and characters per chunk
    enriched = await enrich_chunks(chunks)

    # 5. Generate embeddings
    embedded = await embed_passages_batch(enriched)

    # 6. Insert into database
    for passage in embedded:
        await db.execute("""
            INSERT INTO passages
            (work_id, book, section, original_text, translation, embedding, themes, characters)
            VALUES (:work_id, :book, :section, :original, :translation, :embedding, :themes, :characters)
        """, {
            "work_id": work_id,
            **passage
        })

    # 7. Invalidate caches
    await invalidate_work_caches(work_id)
```

---

## 9. Infrastructure

### Recommended Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Database | PostgreSQL 15 + pgvector | Vector storage, full-text search |
| Cache | Redis 7 | Query cache, embedding cache |
| Task Queue | Celery + Redis | Batch embedding, cluster updates |
| API | FastAPI + Uvicorn | HTTP server |
| Load Balancer | nginx | SSL termination, routing |
| Hosting | AWS RDS + ElastiCache | Managed services |

### Resource Estimates

| Corpus Size | PostgreSQL | Redis | API Servers |
|-------------|------------|-------|-------------|
| 10,000 passages | 1 GB | 512 MB | 1 |
| 100,000 passages | 10 GB | 2 GB | 2 |
| 1,000,000 passages | 100 GB | 8 GB | 4 |

### Docker Compose (Development)

```yaml
version: '3.8'

services:
  db:
    image: pgvector/pgvector:pg15
    environment:
      POSTGRES_DB: classics
      POSTGRES_USER: classics
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build: ./backend
    environment:
      DATABASE_URL: postgresql://classics:${DB_PASSWORD}@db/classics
      REDIS_URL: redis://redis:6379
      OPENAI_API_KEY: ${OPENAI_API_KEY}
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis

  worker:
    build: ./backend
    command: celery -A app.worker worker --loglevel=info
    environment:
      DATABASE_URL: postgresql://classics:${DB_PASSWORD}@db/classics
      REDIS_URL: redis://redis:6379
      OPENAI_API_KEY: ${OPENAI_API_KEY}
    depends_on:
      - db
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - api

volumes:
  pgdata:
```

---

## 10. Migration Path

### Phase 1: Database Migration
1. Set up PostgreSQL with pgvector
2. Migrate existing passages
3. Generate embeddings for existing data
4. Update backend to use PostgreSQL

### Phase 2: Add Caching
1. Deploy Redis
2. Implement embedding cache
3. Implement query result cache
4. Add cache invalidation hooks

### Phase 3: Hybrid Search
1. Add full-text search column and index
2. Implement RRF combination
3. A/B test against pure vector search

### Phase 4: Scale Corpus
1. Build ingestion pipeline
2. Add chunking logic
3. Ingest additional texts
4. Generate theme clusters

### Phase 5: Optimize
1. Monitor query patterns
2. Tune HNSW parameters
3. Add query routing
4. Implement read replicas if needed
