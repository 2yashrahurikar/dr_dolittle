# Port Configuration Update

## Port Changes

- **Frontend**: Changed from port `3000` to `3001`
- **Backend**: Changed from port `8000` to `8001`

## Updated Files

### Backend
- `server/app/core/config.py` - SERVER_PORT changed to 8001
- `server/app/core/config.py` - CORS origins updated to http://localhost:3001
- `server/Dockerfile` - Port 8001
- `docker-compose.yml` - Backend port mapping updated
- `.vscode/launch.json` - Debug configurations use port 8001
- `server/Makefile` - Run command uses port 8001

### Frontend
- `client/lib/api/client.ts` - Default API URL updated to port 8001
- `docker-compose.yml` - Frontend port mapping updated to 3001
- `client/Dockerfile` - Port 3001

## Environment Variables

### Backend (.env)
No changes needed - port is set in config.py default, but you can override:
```
SERVER_PORT=8001
BACKEND_CORS_ORIGINS=["http://localhost:3001"]
```

### Frontend (.env.local)
Update if you have a custom API URL:
```
NEXT_PUBLIC_API_URL=http://localhost:8001/api/v1
```

## Running the Services

### Backend
```bash
cd server
uv run uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend
```bash
cd client
npm run dev -- -p 3001
```

Or update `package.json` scripts to default to port 3001.

## Access URLs

- Frontend: http://localhost:3001
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs

## Fixing zsh Issue with pydantic[email]

The error `zsh: no matches found: pydantic[email]` happens because zsh interprets square brackets as glob patterns.

### Solution: Quote the package spec

```bash
# Use quotes
uv pip install "pydantic[email]"

# Or escape the brackets
uv pip install pydantic\[email\]
```

### Better: Use pyproject.toml

The `pydantic[email]` dependency is already included in `pyproject.toml`, so just install from there:

```bash
cd server
uv pip install -e .
```

This will install all dependencies including `pydantic[email]` without any zsh issues!

