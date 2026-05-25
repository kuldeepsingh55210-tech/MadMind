# MedMind 🧠

> AI-powered medical knowledge assistant — monorepo.

## Project Structure

```
medmind/
├── apps/
│   ├── web/          # Next.js 14 · TypeScript · Tailwind CSS · App Router
│   └── api/          # Python FastAPI
├── docker-compose.yml
├── .env.example
└── README.md
```

## Prerequisites

| Tool | Version |
|------|---------|
| Node.js | ≥ 18 |
| Python | ≥ 3.11 |
| Docker + Docker Compose | latest |

---

## Quick Start

### 1. Clone & configure environment

```bash
cp .env.example .env
# Fill in your secrets in .env
```

### 2. Start infrastructure services

```bash
docker-compose up -d
```

This starts:
- **PostgreSQL 16** → `localhost:5432`
- **ChromaDB** → `localhost:8001`
- **Redis 7** → `localhost:6379`

### 3. Run the API (FastAPI)

```bash
cd apps/api
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

API docs available at → http://localhost:8000/docs

### 4. Run the Web App (Next.js)

```bash
cd apps/web
npm install
npm run dev
```

Frontend available at → http://localhost:3000

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Service health check |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc UI |

---

## Environment Variables

See [`.env.example`](.env.example) for all required variables.

---

## Tech Stack

### Web (`apps/web`)
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Auth**: Clerk

### API (`apps/api`)
- **Framework**: FastAPI
- **Language**: Python 3.11+
- **ORM**: SQLAlchemy (async) + Alembic
- **AI**: LangChain + OpenAI
- **Vector DB**: ChromaDB
- **Cache**: Redis

### Infrastructure
- **Database**: PostgreSQL 16
- **Vector Store**: ChromaDB
- **Cache / Rate-limit store**: Redis 7
