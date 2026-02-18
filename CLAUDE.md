# Claude Context File

This file provides context for Claude Code sessions working on this project.

## Project Overview

A scholarly search engine for classical and historical literature that uses AI to understand natural language queries and return relevant passages with proper citations.

**Current State**: MVP complete with ~7,245 passages across 8 works.

## Key Documentation

Read these files for full context:

| File | Purpose |
|------|---------|
| `README.md` | User-facing setup instructions and API docs |
| `IMPLEMENTATION.md` | Technical implementation details, architecture, all code explained |
| `SCALING.md` | Plan for scaling to 100K+ passages (PostgreSQL, pgvector, caching, hybrid search) |
| `COMMERCIAL_PLAN.md` | Business model, pricing, legal requirements, corpus expansion roadmap |

## Architecture

```
Frontend (Next.js 14 + TypeScript + Tailwind)
    ↓
Backend (FastAPI + SQLite)
    ↓
Services:
  - query_parser.py → GPT-4o-mini extracts ONLY explicitly stated info
  - text_search.py → Hybrid: keyword matching + vector similarity + metadata
  - perseus.py → Perseus Digital Library integration (future)
    ↓
Database (SQLite with embeddings stored as BLOB)
```

## Current Corpus (~7,245 passages)

| Work | Author | Passages | Greek |
|------|--------|----------|-------|
| Essays | Montaigne | ~3,020 | N/A (French) |
| Republic | Plato | ~1,200 | ✓ 100% |
| Iliad | Homer | ~940 | ✓ 100% |
| Odyssey | Homer | ~800 | ✓ 100% |
| Apology | Plato | ~580 | ✗ |
| Meditations | Marcus Aurelius | ~359 | ✗ (Greek original lost, Latin translation exists) |
| The Prince | Machiavelli | ~288 | N/A (Italian) |
| Symposium | Plato | ~80 | ✗ |

- English translations from Project Gutenberg (public domain)
- Greek text from Perseus/Open Greek and Latin via CTS API
- **~3,000 passages (40%) have side-by-side Greek** (Homer + Plato's Republic)

## Search Algorithm

The search now uses a hybrid approach:

1. **Query Parsing** (conservative): Only extracts explicitly stated author/work/themes/characters
2. **Keyword Matching**: Searches translation text for query terms (+30% weight)
3. **Metadata Matching**: Checks themes/characters arrays (+15% each)
4. **Vector Similarity**: Cosine similarity of embeddings (60% of final score)

**Important**: The query parser is intentionally conservative. It does NOT infer:
- Author from character (e.g., "Aeneas" doesn't assume Virgil's Aeneid)
- Work from theme (e.g., "stoic" doesn't assume Meditations)
- Themes that aren't explicitly mentioned

## Directory Structure

```
classicsSearchEngine/
├── frontend/           # Next.js app
│   ├── app/           # Pages (page.tsx, layout.tsx)
│   └── components/    # SearchBar, ResultCard, LoadingState
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI entry
│   │   ├── routers/search.py # API endpoints
│   │   ├── services/         # query_parser, text_search, perseus
│   │   ├── models/schemas.py # Pydantic models
│   │   └── database/
│   │       ├── db.py         # SQLite operations + search
│   │       ├── seed.py       # Initial seed data
│   │       ├── gutenberg.py  # Gutenberg ingestion pipeline
│   │       └── greek_alignment.py  # Perseus Greek alignment
│   └── classics.db           # SQLite database
└── docs (*.md files)
```

## Running the Project

```bash
# Backend
cd backend && source venv/bin/activate
uvicorn app.main:app --reload

# Frontend
cd frontend && npm run dev
```

## Environment Variables

Backend `.env`:
```
OPENAI_API_KEY=sk-...
DATABASE_URL=sqlite:///./classics.db
```

## Common Tasks

### Add a new text from Gutenberg
Edit `backend/app/database/gutenberg.py`, add to `GUTENBERG_TEXTS` dict, then:
```bash
cd backend && source venv/bin/activate
python -m app.database.gutenberg
```

### Add Greek text for a work
Edit `backend/app/database/greek_alignment.py`, add to `TEXT_URNS` dict, then:
```bash
python -m app.database.greek_alignment
```

### Clear and reseed database
```bash
rm backend/classics.db
python -m app.database.gutenberg
python -m app.database.greek_alignment
```

### Test search quality
```bash
cd backend && source venv/bin/activate
python << 'EOF'
import asyncio
from dotenv import load_dotenv
load_dotenv()
from app.services.query_parser import parse_query
from app.services.text_search import search_texts

async def test(q):
    interp = await parse_query(q)
    results = await search_texts(q, interp, limit=3)
    print(f'"{q}" -> {len(results)} results')
    for r in results:
        print(f'  [{r.relevance_score:.2f}] {r.passage.citation}')

asyncio.run(test("aeneas"))
asyncio.run(test("allegory of the cave"))
EOF
```

## Current Priorities

1. ✅ MVP complete
2. ✅ Expand corpus to 7,400+ passages
3. ✅ Add Greek text for Homer + Plato Republic (40% coverage)
4. ✅ Fix query parser to be conservative (no over-inference)
5. ✅ Add keyword matching to search
6. ⏳ Line-by-line Greek alignment (current: proportional chunking)
7. ⏳ Beta testing with users
8. ⏳ Authentication + billing
9. ⏳ Scale infrastructure

## Known Issues

1. **Greek alignment is approximate**: Greek text is chunked proportionally across passages, not line-by-line aligned. Perseus English API returns 500 errors, so we can't fetch aligned translations.

2. **Book structure varies by work**: Some works (Meditations) have proper book structure, others (Homer) show all passages as "Book 1" due to Gutenberg formatting.

3. **First passages contain summaries**: Butler's Iliad translation has chapter summaries at the start of each book that got chunked as passages.

4. **Gutenberg texts include commentary**: Some Gutenberg texts (especially philosophy) include translator introductions and scholarly notes. The ingestion pipeline has special handling for Marcus Aurelius to skip the biographical intro, but other works may need similar treatment.

## Notes for Claude

- **Query parsing must be conservative**: Only extract what's explicitly stated. "Aeneas" should NOT infer Virgil's Aeneid (Aeneas is also in the Iliad).
- Use public domain translations only (pre-1929)
- The search blends keyword matching (40%) with vector similarity (60%)
- Greek text is available for Homer (Iliad, Odyssey) and Plato's Republic only
- When adding new texts, always run both gutenberg.py and greek_alignment.py

## Long-Term Vision

See `COMMERCIAL_PLAN.md` for full details:
- Year 1: Greco-Roman + Medieval + Renaissance (50K passages)
- Year 2: 17th-19th century European (42K passages)
- Year 3: World classics - Chinese, Indian, Islamic, Japanese (24K passages)
