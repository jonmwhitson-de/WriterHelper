# Fiction Studio

A local-first fiction writing application with AI-powered tools for critique, rewriting, and world-building.

## Features

- **AI Writing Assist**: Get intelligent suggestions for rewrites, continuations, and dialogue improvements
- **Lore Builder**: Create and manage your world bible with AI-assisted development
- **Continuity Check**: Automatically detect contradictions with your established lore
- **Local-First**: All processing happens on your machine using vLLM

## Tech Stack

- **Frontend**: Next.js 14 + TypeScript + Tailwind + TipTap
- **Backend**: Python 3.11 + FastAPI + SQLite + SQLModel
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2) + FAISS
- **Inference**: vLLM (Qwen 2.5 14B) + optional xAI Grok

## Requirements

- Docker with NVIDIA GPU support (for vLLM)
- 24GB+ VRAM GPU
- Node.js 20+
- Python 3.11+
- pnpm

## Quick Start

### Development (without GPU)

```bash
# Install dependencies
pnpm install

# Start with mock vLLM
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

### Production (with GPU)

```bash
# Build and start all services
docker-compose up -d
```

The application will be available at:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- vLLM: http://localhost:8001

## Project Structure

```
fiction-studio/
├── apps/
│   ├── web/          # Next.js frontend
│   └── api/          # FastAPI backend
├── docs/
│   └── prompts/      # AI prompt templates
├── data/             # SQLite + FAISS indices
└── docker/           # Docker configurations
```

## Configuration

Copy `.env.example` to `.env` and configure:

```env
# Required
DATABASE_URL=sqlite:///./data/fiction_studio.db
VLLM_ENDPOINT=http://vllm:8000

# Optional: Enable cloud provider
PROVIDER_MODE=hybrid
XAI_API_KEY=your-key-here
```

## License

MIT
