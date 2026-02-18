# Classical Texts Search Engine - Implementation Documentation

## Overview

This document describes the implementation of a scholarly search engine for Greek and Roman classical texts. The application allows users to search ancient texts using natural language queries and displays results with original language text alongside English translations.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Next.js UI    │────▶│  FastAPI Backend │────▶│   OpenAI GPT-4  │
│  (Search Page)  │     │   (API Server)   │     │ (Query Parser)  │
└─────────────────┘     └────────┬─────────┘     └─────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
              ┌──────────┐ ┌──────────┐ ┌──────────┐
              │ SQLite + │ │  Vector  │ │ Perseus  │
              │ Metadata │ │Embeddings│ │   API    │
              └──────────┘ └──────────┘ └──────────┘
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Frontend | Next.js 14 | React framework with App Router |
| Styling | Tailwind CSS | Utility-first CSS with scholarly theme |
| Language | TypeScript | Type safety for frontend |
| Backend | FastAPI | High-performance Python API |
| ORM | SQLAlchemy | Database abstraction |
| Database | SQLite | Lightweight, file-based storage |
| AI - Parsing | GPT-4o-mini | Natural language query understanding |
| AI - Search | text-embedding-3-small | Semantic similarity search |
| External | Perseus Digital Library | Classical text source (prepared for future integration) |

## Project Structure

```
classicsSearchEngine/
├── frontend/
│   ├── app/
│   │   ├── page.tsx              # Main search page with state management
│   │   ├── layout.tsx            # Root layout with metadata
│   │   └── globals.css           # Tailwind config + custom styles
│   ├── components/
│   │   ├── SearchBar.tsx         # Search input with loading state
│   │   ├── ResultCard.tsx        # Passage display with expand/collapse
│   │   └── LoadingState.tsx      # Skeleton loader animation
│   ├── package.json              # Dependencies
│   ├── tailwind.config.ts        # Custom theme (parchment colors, serif fonts)
│   ├── tsconfig.json             # TypeScript configuration
│   └── next.config.mjs           # API proxy to backend
│
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app with CORS middleware
│   │   ├── routers/
│   │   │   └── search.py         # API endpoints
│   │   ├── services/
│   │   │   ├── query_parser.py   # GPT-4 integration
│   │   │   ├── text_search.py    # Search logic
│   │   │   └── perseus.py        # Perseus API client
│   │   ├── models/
│   │   │   └── schemas.py        # Pydantic models
│   │   └── database/
│   │       ├── db.py             # SQLite connection + vector ops
│   │       └── seed.py           # Sample data loader
│   ├── requirements.txt          # Python dependencies
│   └── .env                      # Environment variables
│
└── README.md                     # User documentation
```

## Implementation Details

### Frontend Components

#### `app/page.tsx`
The main search page component that:
- Manages search state (query, results, loading, errors)
- Displays search suggestions for new users
- Shows query interpretation badges
- Renders result cards with relevance scores

#### `components/SearchBar.tsx`
A controlled input component featuring:
- Submit on Enter or button click
- Loading spinner during search
- Disabled state while searching

#### `components/ResultCard.tsx`
Displays individual search results with:
- Citation header with relevance score
- Two-column layout: original text | translation
- Theme tags in footer
- "Show more context" expansion for long passages

#### `components/LoadingState.tsx`
Animated skeleton loader showing:
- Three placeholder cards
- Pulsing animation
- "Searching through ancient texts..." message

### Backend Services

#### `services/query_parser.py`
Integrates with OpenAI GPT-4o-mini to:
- Parse natural language queries
- Extract structured parameters:
  - `author`: Homer, Virgil, Marcus Aurelius, etc.
  - `work`: Iliad, Meditations, Argonautica, etc.
  - `themes`: combat, stoicism, love, death, etc.
  - `characters`: Achilles, Hector, Jason, etc.
  - `book`, `section`: Specific references

Example transformation:
```
Input:  "Achilles fighting Hector in the Iliad"
Output: {
  "author": "Homer",
  "work": "Iliad",
  "themes": ["combat", "heroism", "fate"],
  "characters": ["Achilles", "Hector"]
}
```

#### `services/text_search.py`
Combines multiple search strategies:
1. **Vector similarity**: Cosine similarity between query embedding and passage embeddings
2. **Metadata filtering**: Author, work, book/section matching
3. **Theme matching**: Boost score for matching themes
4. **Character matching**: Boost score for matching characters

Scoring formula:
```
final_score = 0.3 * metadata_score + 0.7 * vector_similarity
```

#### `database/db.py`
SQLite database operations including:
- Schema creation with indexes
- Embedding serialization (float array → bytes)
- Cosine similarity calculation using NumPy
- Parameterized queries for filtering

### Database Schema

```sql
CREATE TABLE passages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT NOT NULL,
    work TEXT NOT NULL,
    book TEXT,
    section TEXT,
    original_text TEXT NOT NULL,
    translation TEXT NOT NULL,
    language TEXT NOT NULL CHECK(language IN ('greek', 'latin')),
    themes TEXT DEFAULT '[]',      -- JSON array
    characters TEXT DEFAULT '[]',  -- JSON array
    embedding BLOB                 -- Serialized float array
);

CREATE INDEX idx_author ON passages(author);
CREATE INDEX idx_work ON passages(work);
CREATE INDEX idx_language ON passages(language);
```

### Seed Data

The database is seeded with 23 passages from three core texts:

#### Homer's Iliad (7 passages)
| Book.Section | Content |
|--------------|---------|
| 1.1-7 | Opening invocation ("Sing, O goddess, the anger of Achilles...") |
| 5.1-8 | Diomedes' aristeia - Athena grants him divine fire |
| 5.330-342 | Diomedes wounds Aeneas |
| 6.440-465 | Hector and Andromache's farewell |
| 22.131-144 | Hector swoops like an eagle before the duel |
| 22.359-366 | Hector's dying plea for burial |
| 24.486-506 | Achilles and Priam weep together |

#### Apollonius' Argonautica (6 passages)
| Book.Section | Content |
|--------------|---------|
| 1.1-4 | Opening invocation to Apollo |
| 1.1207-1239 | Heracles left behind searching for Hylas |
| 1.1261-1272 | Heracles' anger at the Argonauts |
| 2.178-193 | Jason sows the dragon's teeth |
| 3.275-298 | Medea falls in love with Jason |
| 4.1635-1650 | Jason and Medea's marriage |

#### Marcus Aurelius' Meditations (10 passages)
| Book.Section | Theme |
|--------------|-------|
| 2.1 | Preparing for difficult people |
| 2.14 | Living in the present moment |
| 4.3 | Inner retreat vs. physical retreat |
| 4.49 | Urgency of life |
| 5.16 | The soul dyed by thoughts |
| 6.15 | Thinking with universal intelligence |
| 7.9 | External things don't touch the soul |
| 8.47 | Pain comes from our judgments |
| 9.3 | Departing life with strength |
| 10.16 | No longer wandering |

## API Endpoints

### POST /api/search

Search classical texts with natural language.

**Request:**
```json
{
  "query": "passage from Iliad where Diomedes fights"
}
```

**Response:**
```json
{
  "results": [
    {
      "passage": {
        "original": "ἔνθ᾽ αὖ Τυδεΐδῃ Διομήδεϊ...",
        "translation": "Then Pallas Athena gave Tydeus' son Diomedes...",
        "citation": "Homer, Iliad 5.1-8",
        "language": "greek"
      },
      "relevance_score": 0.94,
      "themes": ["divine favor", "heroism", "combat", "glory"]
    }
  ],
  "query_interpretation": {
    "author": "Homer",
    "work": "Iliad",
    "characters": ["Diomedes"],
    "themes": ["combat"]
  }
}
```

### GET /api/works

List available works in the database.

**Response:**
```json
{
  "works": [
    {
      "id": "Homer:Iliad",
      "author": "Homer",
      "title": "Iliad",
      "language": "greek"
    }
  ]
}
```

### GET /api/health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

## Design Decisions

### Why SQLite instead of PostgreSQL with pgvector?
- Simpler deployment (single file database)
- No external dependencies for MVP
- Vector operations implemented in Python with NumPy
- Easy to migrate to pgvector later if needed

### Why GPT-4o-mini instead of GPT-4?
- Faster response times for query parsing
- Lower cost per request
- Sufficient accuracy for structured extraction
- GPT-4 can be swapped in for complex queries

### Why separate original text and translation?
- Scholars need access to source language
- Side-by-side comparison aids understanding
- Allows language-specific styling (Greek fonts)

### Why include query interpretation in response?
- Transparency about how the query was understood
- Helps users refine searches
- Debugging aid for developers

## Future Enhancements

1. **Perseus Integration**: Fetch additional texts on-demand from Perseus Digital Library
2. **Related Passages**: Suggest similar passages based on themes/embeddings
3. **Advanced Filters**: UI for filtering by author, work, book
4. **Citation Links**: Deep links to external scholarly resources
5. **User Annotations**: Save and annotate favorite passages
6. **Expanded Corpus**: Add Virgil's Aeneid, Plato's dialogues, more Stoics

## Running the Application

### Prerequisites
- Node.js 18+
- Python 3.11+
- OpenAI API key

### Backend Setup
```bash
cd backend
source venv/bin/activate
# Edit .env to add OPENAI_API_KEY
python -m app.database.seed
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Testing
Visit http://localhost:3000 and try:
- "Achilles and Hector's duel"
- "Stoic passages about adversity"
- "Hercules in the Argonautica"
- "Meditations on death"

## Dependencies

### Frontend (package.json)
- next: 14.2.3
- react: ^18.3.1
- typescript: ^5.4.5
- tailwindcss: ^3.4.3

### Backend (requirements.txt)
- fastapi: 0.109.0
- uvicorn: 0.27.0
- sqlalchemy: 2.0.25
- openai: 1.12.0
- numpy: 1.26.3
- httpx: 0.26.0
- python-dotenv: 1.0.0
