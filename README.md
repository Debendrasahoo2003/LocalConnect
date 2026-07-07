# LocalConnect

A neighborhood community platform connecting local residents, businesses, and events.

## Tech Stack

**Backend:** Python 3.12, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL, Redis, Celery, Socket.IO, JWT Auth

**Frontend:** Next.js 15, React 19, TypeScript, Tailwind CSS, Zustand, TanStack Query, Mapbox GL, Socket.IO Client

## Features

- **Social Feed** — Create, share, and engage with neighborhood posts
- **Neighborhoods** — Join and manage local community groups
- **Events** — Create, discover, and RSVP to local events
- **Marketplace** — Buy, sell, and trade within your community
- **Businesses** — Discover and review local businesses
- **Messaging** — Real-time direct and group chat
- **Safety Alerts** — Report and track community safety issues
- **Polls & Announcements** — Gather feedback and share news
- **Moderation & Admin** — Content moderation and platform administration

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.12
- Node.js 22
- PostgreSQL 16
- Redis 7

### Development Setup

```bash
# Start infrastructure
docker compose -f docker/docker-compose.yml up -d

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:create_app --host 0.0.0.0 --port 8000 --reload --factory

# Frontend
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

### Production Deployment

```bash
docker compose -f docker/docker-compose.prod.yml up -d
```

## Project Structure

```
backend/
├── app/
│   ├── api/v1/          # API route handlers
│   ├── core/            # Config, DB, auth, cache
│   ├── models/          # SQLAlchemy ORM models
│   ├── schemas/         # Pydantic validation schemas
│   ├── services/        # Business logic layer
│   ├── repositories/    # Data access layer
│   └── tasks/           # Celery async tasks
├── migrations/          # Alembic DB migrations
└── Dockerfile

frontend/
├── src/
│   ├── app/             # Next.js App Router pages
│   ├── components/      # React components
│   ├── hooks/           # Custom React hooks
│   ├── lib/             # Utilities, API client
│   ├── stores/          # Zustand state stores
│   ├── providers/       # React context providers
│   └── types/           # TypeScript type definitions
└── Dockerfile
```

## API Documentation

When running in debug mode, Swagger docs are available at `/api/v1/docs`.
