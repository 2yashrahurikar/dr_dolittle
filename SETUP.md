# Setup Guide - Medical Test Preparation Platform

## Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.11+
- **Docker** and Docker Compose (recommended)
- **MongoDB** (if not using Docker)
- **Redis** (if not using Docker)

## Quick Start with Docker

1. **Clone the repository** (if not already done)

2. **Set up environment variables**:
   ```bash
   # Backend
   cp server/.env.example server/.env
   # Edit server/.env and update:
   # - SECRET_KEY (generate a secure random string)
   # - OPENAI_API_KEY (if using OpenAI)
   # - ANTHROPIC_API_KEY (if using Anthropic)
   
   # Frontend
   cp client/.env.local.example client/.env.local
   # Edit client/.env.local if needed
   ```

3. **Start services with Docker Compose**:
   ```bash
   docker-compose up -d
   ```

   This will start:
   - MongoDB on port 27017
   - Redis on port 6379
   - Qdrant on ports 6333, 6334
   - Backend API on port 8000
   - Frontend on port 3000

4. **Access the application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Manual Setup (Without Docker)

### Backend Setup

1. **Install uv** (if not already installed):
   ```bash
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Or with pip
   pip install uv
   ```

2. **Create virtual environment and install dependencies**:
   ```bash
   cd server
   uv venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   
   # Install dependencies
   uv pip sync
   # Or to install in editable mode
   uv pip install -e .
   ```
   
   **Alternative: Use uv run (no venv activation needed)**:
   ```bash
   cd server
   # uv will automatically create and use a venv
   uv pip install -e .
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start MongoDB and Redis** (or use Docker for these):
   ```bash
   # MongoDB
   mongod
   
   # Redis (in another terminal)
   redis-server
   ```

5. **Run the backend**:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. **Install dependencies**:
   ```bash
   cd client
   npm install
   ```

2. **Set up environment variables**:
   ```bash
   cp .env.local.example .env.local
   # Edit .env.local if needed
   ```

3. **Run the frontend**:
   ```bash
   npm run dev
   ```

## First Time Setup

After starting the services:

1. **Register a new user**:
   - Go to http://localhost:3000/register
   - Create an account

2. **Test the API**:
   - Visit http://localhost:8000/docs
   - Try the `/api/v1/auth/register` endpoint
   - Try the `/api/v1/auth/login` endpoint

## Development Workflow

1. **Backend changes**: The server will auto-reload with `--reload` flag
2. **Frontend changes**: Next.js will hot-reload automatically
3. **Database changes**: MongoDB will persist data in Docker volumes

## Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clears data)
docker-compose down -v
```

## Troubleshooting

### MongoDB Connection Issues
- Check if MongoDB is running: `docker ps`
- Check connection string in `server/.env`

### Redis Connection Issues
- Check if Redis is running: `docker ps`
- Check Redis URL in `server/.env`

### Port Already in Use
- Change ports in `docker-compose.yml` or stop conflicting services

### Environment Variables Not Loading
- Ensure `.env` files are in correct locations
- Check variable names match settings in `server/app/core/config.py`

## Next Steps

- See [Implementation Roadmap](./10-medical-prep-module/implementation-roadmap.md)
- See [Testing Strategy](./10-medical-prep-module/testing-strategy.md)
- See [RBAC Implementation](./10-medical-prep-module/rbac-implementation.md)

