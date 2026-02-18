# Commercial Release Plan

## Executive Summary

Transform the Classical Texts Search Engine into a subscription-based SaaS product serving students, scholars, writers, and lifelong learners who engage with historical literature.

---

## Part 1: Commercial Release Strategy

### Target Market

| Segment | Size | Willingness to Pay | Priority |
|---------|------|-------------------|----------|
| Graduate students (Classics, Philosophy, Literature) | 50,000+ US | Medium | High |
| Undergraduate students | 500,000+ US | Low-Medium | Medium |
| Independent scholars & writers | 100,000+ | High | High |
| High school AP/IB programs | 30,000 teachers | Medium (institutional) | Medium |
| Lifelong learners / book clubs | 1M+ | Medium | Low (volume) |
| Academic institutions (site licenses) | 4,000 US universities | High | High |

### Competitive Landscape

| Competitor | Strengths | Weaknesses | Our Advantage |
|------------|-----------|------------|---------------|
| Perseus Digital Library | Free, comprehensive | No semantic search, dated UI | AI-powered natural language search |
| Loeb Classical Library | Authoritative translations | Expensive ($500+/yr), no search | Affordable, superior search |
| Google Books | Massive corpus | No specialized features | Curated, scholarly focus |
| JSTOR | Academic trust | Articles not primary texts | Primary text focus |
| ChatGPT | Conversational | Hallucinates citations, no sources | Verified citations, actual texts |

### Pricing Model

#### Tiered Subscription

| Tier | Price | Features |
|------|-------|----------|
| **Free** | $0 | 10 searches/day, 3 core texts, no Greek/Latin display |
| **Scholar** | $9/month | Unlimited searches, full corpus, side-by-side text, export |
| **Pro** | $19/month | + API access, bulk export, reading lists, annotations |
| **Institution** | $500-5000/year | Site license, SSO, usage analytics, LMS integration |

#### Alternative: Usage-Based

| Usage | Price |
|-------|-------|
| First 50 searches/month | Free |
| 51-500 searches | $0.05/search |
| 500+ searches | $0.02/search |
| API calls | $0.10/call |

**Recommendation**: Start with tiered subscriptions for predictable revenue, add usage-based API pricing for developers.

### Revenue Projections (Year 1-3)

| Year | Free Users | Paid Users | Institutions | ARR |
|------|------------|------------|--------------|-----|
| 1 | 10,000 | 500 | 5 | $70K |
| 2 | 50,000 | 3,000 | 30 | $500K |
| 3 | 150,000 | 12,000 | 100 | $2M |

---

### Legal Requirements

#### 1. Text Licensing

| Text Category | Status | Action Required |
|---------------|--------|-----------------|
| Ancient texts (Greek/Latin) | Public domain | None |
| Pre-1929 translations | Public domain (US) | Verify publication dates |
| Post-1929 translations | Copyrighted | License or exclude |
| Modern scholarly editions | May have editorial copyright | Use public domain editions |

**Strategy**:
- Phase 1: Use only public domain translations (Butler, Murray, Long, Jowett)
- Phase 2: License select modern translations from publishers
- Phase 3: Commission new translations for key texts

#### 2. API Terms Compliance

| Service | Commercial Use | Requirements |
|---------|---------------|--------------|
| OpenAI API | Allowed | Follow usage policies, don't claim AI-generated text is human |
| Perseus texts | Check license | May need permission for commercial use |

#### 3. Business Formation

- [ ] Form LLC or C-Corp
- [ ] Register trademarks (app name, logo)
- [ ] Draft Terms of Service
- [ ] Draft Privacy Policy (GDPR, CCPA compliant)
- [ ] Obtain business insurance

#### 4. Payment Processing

- Stripe for subscriptions
- Handle VAT for EU customers
- Provide invoices for institutions

---

### Go-to-Market Strategy

#### Phase 1: Soft Launch (Months 1-3)

1. **Build waitlist** via landing page
2. **Beta with 100 users** from:
   - r/AncientGreek, r/latin, r/classics subreddits
   - Classics Twitter/X community
   - Graduate student mailing lists
3. **Gather feedback** on search quality, missing texts, UI
4. **Iterate** based on feedback

#### Phase 2: Public Launch (Months 4-6)

1. **Product Hunt launch**
2. **Press outreach**:
   - Chronicle of Higher Education
   - Inside Higher Ed
   - Literary Review
   - Classics-focused podcasts
3. **Content marketing**:
   - Blog: "How to Research Homer in 2025"
   - YouTube: Demo videos, professor interviews
   - Twitter threads on interesting passages
4. **Free tier** to drive adoption

#### Phase 3: Institutional Sales (Months 6-12)

1. **Target librarians** at research universities
2. **Conference presence**:
   - American Philological Association (SCS)
   - Modern Language Association
   - Renaissance Society of America
3. **Pilot programs** with 5-10 universities
4. **Case studies** from pilot schools

#### Phase 4: Expansion (Year 2+)

1. Expand corpus (see Part 2)
2. Add language learning features
3. API marketplace for EdTech integrations
4. Mobile apps

---

### Technical Requirements for Launch

| Requirement | Status | Priority |
|-------------|--------|----------|
| User authentication | Not built | P0 |
| Subscription billing (Stripe) | Not built | P0 |
| Usage tracking/limits | Not built | P0 |
| Admin dashboard | Not built | P1 |
| Export features | Not built | P1 |
| Reading lists / bookmarks | Not built | P2 |
| Annotations | Not built | P2 |
| API rate limiting | Not built | P1 |
| Analytics (Mixpanel/Amplitude) | Not built | P1 |
| Error monitoring (Sentry) | Not built | P0 |

### Infrastructure for Production

| Component | Development | Production |
|-----------|-------------|------------|
| Database | SQLite | PostgreSQL (AWS RDS) |
| Hosting | Local | AWS ECS or Vercel + Railway |
| CDN | None | CloudFlare |
| Monitoring | None | Datadog or CloudWatch |
| Backups | None | Automated daily |

### Cost Structure (Monthly at Scale)

| Item | 1K users | 10K users | 100K users |
|------|----------|-----------|------------|
| OpenAI API | $100 | $800 | $5,000 |
| Hosting (AWS) | $50 | $300 | $2,000 |
| Database | $50 | $200 | $1,000 |
| CDN/Bandwidth | $20 | $100 | $500 |
| Stripe fees | 2.9% | 2.9% | 2.9% |
| **Total** | **$250** | **$1,500** | **$9,000** |

---

## Part 2: Expanding to All Classical Literature

### Vision

Expand from Greco-Roman texts to become the definitive search engine for the Western literary canon and world classics.

### Corpus Expansion Roadmap

#### Tier 1: Core Western Canon (Year 1)

| Period | Authors | Works | Est. Passages |
|--------|---------|-------|---------------|
| Ancient Greek | Homer, Plato, Aristotle, Sophocles, Euripides, Thucydides, Herodotus | 50+ | 15,000 |
| Ancient Roman | Virgil, Ovid, Cicero, Seneca, Marcus Aurelius, Tacitus, Livy | 40+ | 12,000 |
| Medieval | Augustine, Aquinas, Dante, Chaucer, Boethius | 20+ | 8,000 |
| Renaissance | Shakespeare, Montaigne, Machiavelli, Erasmus, More | 50+ | 15,000 |
| **Tier 1 Total** | | **160+** | **50,000** |

#### Tier 2: Early Modern (Year 2)

| Period | Authors | Works | Est. Passages |
|--------|---------|-------|---------------|
| 17th Century | Milton, Cervantes, Pascal, Hobbes, Spinoza, Locke | 30+ | 10,000 |
| 18th Century | Voltaire, Rousseau, Hume, Kant, Goethe, Swift, Pope | 40+ | 12,000 |
| 19th Century | Dostoevsky, Tolstoy, Austen, Dickens, Melville, Nietzsche, Kierkegaard | 60+ | 20,000 |
| **Tier 2 Total** | | **130+** | **42,000** |

#### Tier 3: World Classics (Year 3)

| Tradition | Authors | Works | Est. Passages |
|-----------|---------|-------|---------------|
| Chinese | Confucius, Laozi, Zhuangzi, Sun Tzu, Du Fu, Li Bai | 30+ | 8,000 |
| Indian | Vedas, Upanishads, Bhagavad Gita, Kalidasa, Buddhist sutras | 25+ | 7,000 |
| Islamic | Rumi, Hafez, Al-Ghazali, Ibn Khaldun, Omar Khayyam | 20+ | 5,000 |
| Japanese | Tale of Genji, Basho, Sei Shonagon, Noh plays | 15+ | 4,000 |
| **Tier 3 Total** | | **90+** | **24,000** |

#### Tier 4: Modern Classics (Year 3-4)

| Category | Authors | Notes |
|----------|---------|-------|
| 20th Century (public domain) | Joyce, Woolf, Kafka, Proust, Mann | Pre-1929 works only initially |
| Licensed modern | Depends on deals | Publisher partnerships |

### Text Sourcing Strategy

#### Public Domain Sources

| Source | Content | Format | License |
|--------|---------|--------|---------|
| Project Gutenberg | 70,000+ books | Plain text, HTML | Public domain |
| Internet Archive | Millions of scans | PDF, OCR text | Various |
| Perseus Digital Library | Greek/Latin + translations | TEI XML | Academic use |
| WikiSource | Verified transcriptions | Wikitext | CC |
| Standard Ebooks | Professionally formatted | EPUB | Public domain |
| Early English Books Online | Pre-1700 English | Scans + OCR | Check terms |
| Loeb Classical Library (older) | Pre-1929 volumes | Scans | Public domain |

#### Ingestion Pipeline

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Source    │────▶│   Extract   │────▶│   Enrich    │────▶│   Index     │
│  (Gutenberg)│     │  & Clean    │     │  (LLM)      │     │  (pgvector) │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
                           │                   │
                           ▼                   ▼
                    ┌─────────────┐     ┌─────────────┐
                    │   Chunk     │     │  Themes,    │
                    │   (150-250  │     │  Characters,│
                    │    words)   │     │  Embedding  │
                    └─────────────┘     └─────────────┘
```

```python
async def ingest_gutenberg_text(gutenberg_id: str):
    """
    Full pipeline for ingesting a Project Gutenberg text.
    """
    # 1. Download and parse
    raw_text = await fetch_gutenberg(gutenberg_id)
    metadata = extract_gutenberg_metadata(raw_text)
    clean_text = strip_gutenberg_boilerplate(raw_text)

    # 2. Create author/work records
    author_id = await get_or_create_author(
        name=metadata["author"],
        period=classify_period(metadata["year"]),
        language=detect_language(clean_text)
    )

    work_id = await create_work(
        author_id=author_id,
        title=metadata["title"],
        year=metadata["year"],
        genre=classify_genre(metadata, clean_text)
    )

    # 3. Chunk with structure awareness
    if is_poetry(metadata):
        chunks = chunk_poetry(clean_text, stanza_aware=True)
    elif is_drama(metadata):
        chunks = chunk_drama(clean_text, scene_aware=True)
    else:
        chunks = chunk_prose(clean_text)

    # 4. Enrich each chunk with LLM
    enriched_chunks = []
    for chunk in chunks:
        enrichment = await enrich_passage(chunk["text"], metadata)
        chunk["themes"] = enrichment["themes"]
        chunk["characters"] = enrichment["characters"]
        chunk["places"] = enrichment["places"]
        chunk["mood"] = enrichment["mood"]
        enriched_chunks.append(chunk)

    # 5. Generate embeddings in batch
    embedded_chunks = await embed_passages_batch(enriched_chunks)

    # 6. Insert into database
    await bulk_insert_passages(work_id, embedded_chunks)

    return {"work_id": work_id, "passages": len(embedded_chunks)}
```

### Schema Adaptations for Broader Literature

```sql
-- Expanded author metadata
ALTER TABLE authors ADD COLUMN nationality TEXT;
ALTER TABLE authors ADD COLUMN tradition TEXT;  -- 'Western', 'Chinese', 'Indian', etc.
ALTER TABLE authors ADD COLUMN original_language TEXT;  -- 'Ancient Greek', 'Middle English', 'Russian'

-- Expanded work metadata
ALTER TABLE works ADD COLUMN form TEXT;  -- 'prose', 'poetry', 'drama', 'dialogue'
ALTER TABLE works ADD COLUMN original_language TEXT;
ALTER TABLE works ADD COLUMN is_translation BOOLEAN DEFAULT FALSE;
ALTER TABLE works ADD COLUMN translator TEXT;
ALTER TABLE works ADD COLUMN translation_year INT;

-- Expanded passage metadata
ALTER TABLE passages ADD COLUMN places TEXT[];
ALTER TABLE passages ADD COLUMN mood TEXT;  -- 'tragic', 'comedic', 'contemplative', etc.
ALTER TABLE passages ADD COLUMN act TEXT;  -- For drama
ALTER TABLE passages ADD COLUMN scene TEXT;  -- For drama
ALTER TABLE passages ADD COLUMN chapter TEXT;  -- For prose
ALTER TABLE passages ADD COLUMN stanza INT;  -- For poetry
ALTER TABLE passages ADD COLUMN canto TEXT;  -- For epic poetry
```

### Search Adaptations

#### Multi-Language Query Parsing

```python
EXPANDED_QUERY_PROMPT = """
You are a literary expert helping to parse natural language queries about world literature.

Given a user's search query, extract:
- author: The author being searched for
- work: The specific work being referenced
- period: Literary period (Ancient, Medieval, Renaissance, Enlightenment, Romantic, Modern)
- tradition: Literary tradition (Western Classical, Medieval European, Russian, Chinese, etc.)
- form: prose, poetry, drama, dialogue, essay
- themes: Relevant themes or topics
- characters: Specific characters mentioned
- mood: Emotional tone being sought (tragic, comedic, contemplative, etc.)
- book/chapter/act/canto: Specific structural references

Examples:

Query: "Hamlet contemplating death"
Response: {"author": "Shakespeare", "work": "Hamlet", "themes": ["death", "mortality", "existentialism"], "characters": ["Hamlet"], "mood": "contemplative", "form": "drama"}

Query: "Dostoevsky on suffering and redemption"
Response: {"author": "Dostoevsky", "themes": ["suffering", "redemption", "faith"], "tradition": "Russian", "mood": "intense"}

Query: "Montaigne's essays on friendship"
Response: {"author": "Montaigne", "work": "Essays", "themes": ["friendship"], "form": "essay", "period": "Renaissance"}

Query: "Confucian passages about duty to family"
Response: {"tradition": "Chinese", "themes": ["duty", "family", "filial piety"]}
"""
```

#### Genre-Aware Chunking

| Form | Chunk Strategy | Boundary Markers |
|------|---------------|------------------|
| Epic poetry | By passage/episode | Book divisions, scene changes |
| Lyric poetry | By poem or stanza group | Poem breaks, stanza patterns |
| Drama | By speech or scene | Speaker changes, stage directions |
| Prose fiction | By paragraph group | Chapter breaks, scene changes |
| Essays | By argument unit | Paragraph breaks, topic shifts |
| Dialogue | By exchange | Speaker turns, topic shifts |
| Philosophy | By argument | Section breaks, logical divisions |

### UI Adaptations

#### Expanded Filters

```typescript
interface SearchFilters {
  // Existing
  author?: string;
  work?: string;
  themes?: string[];
  characters?: string[];

  // New
  period?: 'Ancient' | 'Medieval' | 'Renaissance' | 'Enlightenment' | 'Romantic' | 'Modern';
  tradition?: 'Western Classical' | 'Medieval European' | 'Russian' | 'Chinese' | 'Indian' | 'Islamic' | 'Japanese';
  form?: 'prose' | 'poetry' | 'drama' | 'dialogue' | 'essay';
  originalLanguage?: string;
  mood?: string;
  yearRange?: [number, number];
}
```

#### Results Display Variants

```typescript
// Poetry display
<div className="poetry-result">
  <div className="stanza">
    {passage.lines.map(line => (
      <div className="verse-line" key={line.number}>
        <span className="line-number">{line.number}</span>
        <span className="verse">{line.text}</span>
      </div>
    ))}
  </div>
</div>

// Drama display
<div className="drama-result">
  <div className="scene-header">{passage.act}.{passage.scene}</div>
  <div className="speech">
    <span className="speaker">{passage.speaker}:</span>
    <span className="dialogue">{passage.text}</span>
  </div>
</div>

// Prose display (existing)
<div className="prose-result">
  <p>{passage.text}</p>
</div>
```

### Quality Control

#### Automated Checks

```python
async def validate_passage(passage: dict) -> list[str]:
    """
    Validate passage quality before indexing.
    Returns list of issues found.
    """
    issues = []

    # Length check
    word_count = len(passage["text"].split())
    if word_count < 20:
        issues.append("Passage too short")
    if word_count > 500:
        issues.append("Passage too long")

    # OCR quality check
    garbage_ratio = count_garbage_chars(passage["text"]) / len(passage["text"])
    if garbage_ratio > 0.05:
        issues.append("Possible OCR errors")

    # Language consistency
    detected_lang = detect_language(passage["text"])
    if detected_lang != passage["expected_language"]:
        issues.append(f"Language mismatch: expected {passage['expected_language']}, got {detected_lang}")

    # Embedding sanity check
    if passage.get("embedding"):
        norm = np.linalg.norm(passage["embedding"])
        if norm < 0.5 or norm > 2.0:
            issues.append("Embedding magnitude unusual")

    return issues
```

#### Human Review Queue

```python
# Flag passages for human review
async def flag_for_review(passage_id: int, reason: str):
    await db.execute("""
        INSERT INTO review_queue (passage_id, reason, created_at)
        VALUES (:id, :reason, NOW())
    """, {"id": passage_id, "reason": reason})

# Review dashboard shows:
# - OCR-flagged passages
# - Theme/character extraction failures
# - User-reported issues
# - Random sample for quality audit
```

### Partnerships

| Partner Type | Examples | Value |
|--------------|----------|-------|
| University presses | Oxford, Cambridge, Harvard | Licensed translations, credibility |
| Digital libraries | HathiTrust, JSTOR | Corpus access, academic network |
| EdTech platforms | Canvas, Blackboard | Distribution, institutional sales |
| Translation publishers | Penguin Classics, Norton | Modern translations |
| Academic societies | APA, MLA, RSA | Conference presence, endorsements |

---

## Appendix: Implementation Timeline

### Year 1

| Quarter | Milestone |
|---------|-----------|
| Q1 | Launch MVP with 50 Greco-Roman works, free tier + paid subscriptions |
| Q2 | Add Medieval texts (Augustine, Aquinas, Dante, Chaucer) |
| Q3 | Add Renaissance texts (Shakespeare, Montaigne, Machiavelli) |
| Q4 | Institutional sales push, 50 works from each period |

### Year 2

| Quarter | Milestone |
|---------|-----------|
| Q1 | Add 17th-18th century (Milton, Voltaire, Rousseau) |
| Q2 | Add 19th century (Dostoevsky, Tolstoy, Nietzsche) |
| Q3 | API launch for developers |
| Q4 | Mobile apps (iOS, Android) |

### Year 3

| Quarter | Milestone |
|---------|-----------|
| Q1 | Chinese classics (Confucius, Laozi, Du Fu) |
| Q2 | Indian classics (Vedas, Bhagavad Gita, Kalidasa) |
| Q3 | Islamic classics (Rumi, Hafez, Al-Ghazali) |
| Q4 | Japanese classics (Genji, Basho) |

---

## Key Success Metrics

| Metric | Year 1 Target | Year 3 Target |
|--------|---------------|---------------|
| Monthly Active Users | 5,000 | 100,000 |
| Paying Subscribers | 500 | 15,000 |
| Institutional Licenses | 10 | 150 |
| Corpus Size (passages) | 50,000 | 200,000 |
| Search Accuracy (user rating) | 4.0/5 | 4.5/5 |
| ARR | $70K | $2.5M |
