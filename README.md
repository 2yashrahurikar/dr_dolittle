# Medical Test Preparation Platform

A comprehensive platform for medical professionals to take scenario-based assessments with AI-powered grading and global ranking.

## Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS, shadcn/ui, Zustand, Axios
- **Backend**: FastAPI, Python 3.11+
- **Database**: MongoDB
- **Vector DB**: Qdrant
- **Cache/Queue**: Redis
- **AI/LLM**: Langchain, OpenAI/Anthropic

## Project Structure

```
drdolittle_poc/
├── client/          # Next.js frontend
├── server/          # FastAPI backend
├── shared/          # Shared types and utilities
└── docs/            # Documentation
```

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- MongoDB
- Redis
- Docker (optional, for containerized setup)

### Local Development Setup

1. **Clone and setup backend**:
   ```bash
   cd server
   # Install uv if not already installed
   # curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Install dependencies using uv
   uv pip install -e .
   ```

2. **Setup frontend**:
   ```bash
   cd client
   npm install
   ```

3. **Start services with Docker**:
   ```bash
   docker-compose up -d
   ```

4. **Start backend**:
   ```bash
   cd server
   uvicorn app.main:app --reload
   ```

5. **Start frontend**:
   ```bash
   cd client
   npm run dev
   ```

## Environment Variables

See `.env.example` files in `client/` and `server/` directories.

## Documentation

- [Product Requirements](./10-medical-prep-module/product-requirements-document.md)
- [Implementation Roadmap](./10-medical-prep-module/implementation-roadmap.md)
- [Scaffolding Plan](./10-medical-prep-module/project-scaffolding-plan.md)
- [RBAC Implementation](./10-medical-prep-module/rbac-implementation.md)
- [Testing Strategy](./10-medical-prep-module/testing-strategy.md)

## License

Proprietary

