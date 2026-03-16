# Spotify Wellness Insights

An end-to-end AI/ML pipeline that integrates the **Spotify Web API** with a **FastAPI** backend to collect, preprocess, and engineer features from music metadata — enabling real-time personalized recommendations and LLM-powered wellness insights.

---

## Features

| Feature | Details |
|---|---|
| **Spotify OAuth** | Full authorization-code flow with cookie-based session |
| **Data Ingestion** | Top tracks & artists pulled from Spotify and persisted to PostgreSQL |
| **Feature Engineering** | Genre distribution, artist frequency, diversity score, genre entropy, preference drift |
| **ML Recommendations** | TF-IDF + cosine similarity engine, popularity-blended ranking |
| **LLM Insights** | GPT-powered music personality, mood indicators, listening patterns & reflection |
| **Snapshot History** | Periodic listening snapshots for longitudinal preference analysis |
| **Async Architecture** | FastAPI + SQLAlchemy async + asyncpg throughout |

---

## Tech Stack

- **Backend**: FastAPI, Python 3.11+, Uvicorn
- **Database**: PostgreSQL, SQLAlchemy (async), Alembic
- **ML**: scikit-learn (TF-IDF, cosine similarity), NumPy
- **LLM**: LangChain, OpenAI (GPT-4o-mini)
- **Auth**: Spotify OAuth 2.0 (authorization code flow)
- **Infra**: Docker, docker-compose

---

## Project Structure

```
spotify-wellness-insights/
├── app/
│   ├── main.py                  # FastAPI app + lifespan
│   ├── config.py                # Pydantic settings
│   ├── api/
│   │   ├── deps.py              # Dependency injection
│   │   ├── auth_routes.py       # POST /auth/login, GET /auth/callback, POST /auth/logout
│   │   ├── user_routes.py       # GET /users/me
│   │   ├── data_routes.py       # POST /data/snapshot, GET /data/history, GET /data/features
│   │   ├── insights_routes.py   # GET /insights/latest, GET /insights/history
│   │   └── recommendation_routes.py  # GET /recommendations
│   ├── db/
│   │   ├── session.py           # Async engine + session factory
│   │   ├── base.py              # DeclarativeBase + model imports
│   │   └── models/              # SQLAlchemy ORM models
│   ├── schemas/                 # Pydantic request/response models
│   ├── services/
│   │   ├── spotify_client.py    # Async Spotify API wrapper
│   │   ├── ingestion_service.py # Upsert artists & tracks
│   │   ├── feature_engineering.py  # Genre/diversity metrics
│   │   ├── recommendation_engine.py # Pipeline orchestrator
│   │   ├── insight_engine.py    # LLM insight generator
│   │   └── snapshot_service.py  # Snapshot CRUD
│   ├── ml/
│   │   ├── tfidf_vectorizer.py  # TF-IDF wrapper
│   │   └── similarity_model.py  # Full ranking pipeline
│   ├── prompts/
│   │   └── listening_insights_prompt.py
│   └── utils/
│       ├── auth_utils.py        # OAuth helpers
│       ├── spotify_utils.py     # Genre/track utilities
│       └── json_parser.py       # Robust JSON parsing
├── alembic/                     # Database migrations
├── scripts/
│   ├── collect_snapshot.py      # Manual snapshot collection
│   └── run_recommendation_job.py
├── tests/
│   ├── test_recommendations.py
│   └── test_insights.py
├── .env.example
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## Quick Start

### 1. Clone and configure

```bash
git clone <repo>
cd spotify-wellness-insights
cp .env.example .env
# Fill in SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, OPENAI_API_KEY
```

### 2. Spotify App Setup

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create an app
3. Add `http://127.0.0.1:8000/auth/callback` as a Redirect URI
4. Copy Client ID and Client Secret into `.env`

### 3. Start with Docker

```bash
docker-compose up --build
```

### 4. Start locally (without Docker)

```bash
# Start PostgreSQL separately, then:
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### 5. Visit the API

- Swagger UI: http://127.0.0.1:8000/docs
- Login: http://127.0.0.1:8000/auth/login

---

## API Endpoints

### Auth
| Method | Path | Description |
|---|---|---|
| `GET` | `/auth/login` | Redirect to Spotify OAuth |
| `GET` | `/auth/callback` | Handle OAuth callback |
| `GET` | `/auth/logout` | Clear session cookie |

### Users
| Method | Path | Description |
|---|---|---|
| `GET` | `/users/me` | Get current user profile |

### Data
| Method | Path | Description |
|---|---|---|
| `POST` | `/data/snapshot` | Collect & persist listening snapshot |
| `GET` | `/data/history` | Retrieve snapshot history |
| `GET` | `/data/features` | Get engineered listening features |

### Insights
| Method | Path | Description |
|---|---|---|
| `GET` | `/insights/latest` | Generate & persist fresh LLM insight |
| `GET` | `/insights/history` | Retrieve past insights |

### Recommendations
| Method | Path | Description |
|---|---|---|
| `GET` | `/recommendations` | Run ML pipeline & get ranked tracks |

---

## ML Recommendation Pipeline

```
User Top Artists
      │
      ▼
Genre Frequency Map
      │
      ▼
Candidate Pool ←── Genre Search + Artist Top Tracks
      │
      ▼
TF-IDF Vectorization (genre documents)
      │
      ▼
Cosine Similarity (user profile vs candidates)
      │
      ▼
Popularity Blend (80% similarity + 20% popularity)
      │
      ▼
Ranked Recommendations (deduplicated, unknown tracks only)
```

---

## Running Tests

```bash
pytest tests/ -v
```

Tests cover:
- TF-IDF vectorizer correctness
- Cosine similarity edge cases
- Deduplication logic
- Genre frequency extraction
- Feature engineering (diversity score, entropy, preference drift)
- JSON parser robustness (fenced code blocks, invalid JSON)
- Prompt builder content verification

---

## Database Migrations

```bash
# Generate a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

---

## Scripts

```bash
# Collect a snapshot for user ID 1
SPOTIFY_ACCESS_TOKEN=<token> python -m scripts.collect_snapshot --user-id 1

# Run recommendation job for user ID 1
SPOTIFY_ACCESS_TOKEN=<token> python -m scripts.run_recommendation_job --user-id 1 --max-results 10
```

---

## Environment Variables

| Variable | Description |
|---|---|
| `SPOTIFY_CLIENT_ID` | Spotify app client ID |
| `SPOTIFY_CLIENT_SECRET` | Spotify app client secret |
| `SPOTIFY_REDIRECT_URI` | OAuth callback URL |
| `DATABASE_URL` | PostgreSQL connection string (asyncpg) |
| `OPENAI_API_KEY` | OpenAI API key |
| `OPENAI_MODEL` | Model name (default: `gpt-4o-mini`) |
| `SECRET_KEY` | App secret key |
| `ENVIRONMENT` | `development` or `production` |
