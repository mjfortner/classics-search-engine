# Classical Texts Search Engine

A scholarly search engine for Greek and Roman classical texts that understands natural language queries and returns relevant passages with proper citations.

## Features

- **Natural Language Search**: Search using plain English queries like "Achilles fighting Hector" or "Stoic passages about adversity"
- **AI-Powered Query Understanding**: GPT-4 parses queries to extract authors, works, themes, and characters
- **Side-by-Side Display**: View original Greek/Latin text alongside English translations
- **Scholarly Citations**: Proper academic citations (Author, Work Book.Section format)
- **Semantic Search**: Vector embeddings for meaning-based relevance ranking

## Tech Stack

- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS
- **Backend**: Python 3.11 + FastAPI + SQLAlchemy
- **Database**: SQLite with vector embeddings
- **AI**: OpenAI GPT-4 (query parsing) + text-embedding-3-small (semantic search)

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- OpenAI API key

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Seed the database
python -m app.database.seed

# Start the server
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at http://localhost:3000

## API Endpoints

### POST /api/search

Search classical texts with natural language.

```json
{
  "query": "passage from Iliad where Diomedes fights"
}
```

Response:
```json
{
  "results": [{
    "passage": {
      "original": "...",
      "translation": "...",
      "citation": "Homer, Iliad 5.1-8",
      "language": "greek"
    },
    "relevance_score": 0.94,
    "themes": ["combat", "heroism"]
  }],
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

### GET /api/health

Health check endpoint.

## Included Texts

The MVP includes passages from:

- **Homer's Iliad** - The wrath of Achilles, Hector and Andromache, the duel
- **Apollonius' Argonautica** - Jason's quest, Heracles left behind, Medea
- **Marcus Aurelius' Meditations** - Stoic philosophy on adversity, mortality, inner peace

## Project Structure

```
classicsSearchEngine/
├── frontend/                 # Next.js application
│   ├── app/
│   │   ├── page.tsx         # Main search page
│   │   └── layout.tsx       # Root layout
│   └── components/
│       ├── SearchBar.tsx    # Search input
│       ├── ResultCard.tsx   # Passage display
│       └── LoadingState.tsx # Loading skeleton
│
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── main.py          # FastAPI entry point
│   │   ├── routers/
│   │   │   └── search.py    # Search endpoints
│   │   ├── services/
│   │   │   ├── query_parser.py    # GPT-4 integration
│   │   │   ├── text_search.py     # Search logic
│   │   │   └── perseus.py         # Perseus API
│   │   ├── models/
│   │   │   └── schemas.py   # Pydantic models
│   │   └── database/
│   │       ├── db.py        # SQLite connection
│   │       └── seed.py      # Data seeding
│   └── requirements.txt
│
└── README.md
```

## Sample Queries

Try these searches:

- "Achilles and Hector's duel"
- "Stoic passages about adversity"
- "Hercules in the Argonautica"
- "Meditations on death"
- "Divine intervention in the Iliad"
- "Jason and Medea"

## License

MIT
