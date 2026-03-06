# Getting Started Guide

Quick start guide for the Auto Captions Python/FastAPI backend.

## Prerequisites

Before you begin, ensure you have installed:

- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **PostgreSQL 13+** - [Download](https://www.postgresql.org/download/)
- **Redis 6.0+** - [Download](https://redis.io/download/)
- **FFmpeg** - [Download](https://ffmpeg.org/download.html)
- **Git** - [Download](https://git-scm.com/)
- **Docker & Docker Compose** (optional, for containerized setup)

### Windows Setup Notes

#### PostgreSQL Installation
1. Download from https://www.postgresql.org/download/windows/
2. Run installer, remember the superuser password
3. Install pgAdmin (included)
4. Add PostgreSQL to PATH:
   ```
   C:\Program Files\PostgreSQL\15\bin
   ```

#### FFmpeg Installation
1. Download from https://ffmpeg.org/download.html
2. Extract to `C:\ffmpeg\`
3. Add to PATH:
   ```
   setx PATH "%PATH%;C:\ffmpeg\bin"
   ```
4. Verify:
   ```
   ffmpeg -version
   ```

#### Redis Installation
Option 1: WSL2
```bash
wsl --install
wsl
sudo apt-get install redis-server
```

Option 2: Windows Native
Download from https://github.com/microsoftarchive/redis/releases or use Docker

#### Python Installation
1. Download from https://www.python.org/downloads/
2. **Important**: Check "Add Python to PATH" during installation
3. Verify installation:
   ```bash
   python --version
   ```

---

## Quick Start (5 minutes)

### 1. Clone the Repository
```bash
cd python_backend
```

### 2. Setup Environment Variables
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration (e.g., in VS Code)
code .env
```

Update these in `.env`:
```env
# Database (must match your PostgreSQL configuration)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/autocaptions
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=autocaptions
DB_HOST=localhost
DB_PORT=5432

# Security (change in production!)
SECRET_KEY=your-super-secret-key-min-32-characters

# Choose your transcription provider
STT_PROVIDER=whisper  # or assemblyai, vosk, coqui

# If using Whisper
OPENAI_API_KEY=sk-... # Get from https://platform.openai.com/api-keys

# If using AssemblyAI
# ASSEMBLYAI_API_KEY=... # Get from https://www.assemblyai.com/

# If using Vosk (offline)
# VOSK_MODEL_PATH=/path/to/vosk/model
```

### 3. Create Python Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Initialize the Database
```bash
# Generate migrations from models
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

Verify in pgAdmin:
- Open pgAdmin (http://localhost:5050)
- Connect to PostgreSQL
- You should see `autocaptions` database with 7 tables

### 6. Start Services

**Terminal 1: FastAPI Server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Terminal 2: Celery Worker** (in project directory, activated venv)
```bash
celery -A app.workers.celery_app worker --loglevel=info
```

Output:
```
ready to accept tasks
```

**Terminal 3: Celery Beat** (optional, for periodic tasks)
```bash
celery -A app.workers.celery_app beat --loglevel=info
```

### 7. Test the Application

**Visit the API Documentation:**
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

**Simple Health Check:**
```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "app_name": "Auto Captions",
  "version": "1.0.0",
  "environment": "development"
}
```

---

## API Quick Test

### 1. Register User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "TestPass123",
    "first_name": "Test",
    "last_name": "User"
  }'
```

Save the `access_token` from the response.

### 2. Create Project
```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Project",
    "description": "My first project"
  }'
```

Save the `id` (project_id) from the response.

### 3. Upload a Video
```bash
curl -X POST "http://localhost:8000/api/v1/media/upload?project_id=YOUR_PROJECT_ID" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -F "file=@your_video.mp4"
```

Save the `id` (media_id) from the response.

### 4. Start Transcription
```bash
curl -X POST http://localhost:8000/api/v1/transcriptions/YOUR_MEDIA_ID/start \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 5. Check Status
Check the status by running this repeatedly:
```bash
curl -X GET http://localhost:8000/api/v1/transcriptions/YOUR_MEDIA_ID/status \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

Wait for status to be `COMPLETED`.

### 6. Export Captions
```bash
curl -X GET "http://localhost:8000/api/v1/captions/YOUR_MEDIA_ID/export?format=srt" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## Using Docker Compose

### Development with Docker

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Run migrations
docker-compose exec app alembic upgrade head

# Create test user
docker-compose exec app bash

# Inside container:
python -c "
from app.db.base import SessionLocal
from app.db.models import User
from app.core.security import hash_password

db = SessionLocal()
user = User(
    email='test@example.com',
    username='testuser',
    password=hash_password('TestPass123'),
    is_active=True
)
db.add(user)
db.commit()
print('User created!')
"

# Exit container
exit

# API available at http://localhost:8000
```

### Stop Services
```bash
docker-compose down
```

---

## Common Issues & Solutions

### Issue: `could not translate host name "postgres" to address`
**Solution**: Make sure PostgreSQL is running
```bash
# Windows (start PostgreSQL service)
net start postgresql-x64-15

# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

### Issue: `psycopg2.OperationalError: FATAL: database "autocaptions" does not exist`
**Solution**: Create the database
```bash
# Windows/macOS/Linux
createdb autocaptions

# Or using psql
psql -U postgres
CREATE DATABASE autocaptions;
\q
```

### Issue: `redis.connection.ConnectionError: Error 111 connecting to localhost:6379`
**Solution**: Start Redis
```bash
# Windows (WSL)
wsl
redis-server

# macOS
brew services start redis

# Linux
sudo systemctl start redis-server

# Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### Issue: FFmpeg command not found
**Solution**: Install FFmpeg or add to PATH
```bash
# Windows - verify installation
ffmpeg -version

# If not found, download from https://ffmpeg.org/download.html
# And add to PATH (C:\ffmpeg\bin)

# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg
```

### Issue: `ModuleNotFoundError: No module named 'app'`
**Solution**: Make sure you're in the `python_backend` directory
```bash
cd python_backend
python -m uvicorn app.main:app --reload
```

### Issue: Port 8000 already in use
**Solution**: Use a different port
```bash
uvicorn app.main:app --reload --port 8001
```

### Issue: `sqlalchemy.exc.ArgumentError: Could not locate a bind configured on SQL Compiler`
**Solution**: Make sure you've run migrations
```bash
alembic upgrade head
```

---

## Project Structure Overview

```
python_backend/
├── app/
│   ├── core/          # Configuration and security
│   ├── db/            # Database models and setup
│   ├── routes/        # API endpoints
│   ├── schemas/       # Pydantic validation models
│   ├── services/      # Business logic
│   ├── utils/         # Helper functions
│   ├── workers/       # Celery tasks
│   └── main.py        # FastAPI app
├── alembic/           # Database migrations
├── logs/              # Application logs
├── uploads/           # Uploaded files
├── temp/              # Temporary files
├── .env.example       # Environment template
├── requirements.txt   # Python dependencies
├── Dockerfile         # Container image
├── docker-compose.yml # Services orchestration
└── README.md          # Full documentation
```

---

## Environment Variables Explained

| Variable | Purpose | Example |
|----------|---------|---------|
| `DATABASE_URL` | PostgreSQL connection | `postgresql://user:pass@localhost/db` |
| `REDIS_URL` | Redis connection | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing key | Min 32 chars, keep secret! |
| `STT_PROVIDER` | Default transcription | `whisper` or `assemblyai` |
| `OPENAI_API_KEY` | Whisper API access | From OpenAI dashboard |
| `ASSEMBLYAI_API_KEY` | AssemblyAI access | From AssemblyAI dashboard |
| `DEBUG` | Debug mode | `true` (dev), `false` (prod) |
| `ENVIRONMENT` | Deployment context | `development` or `production` |

---

## Next Steps

After successful setup:

1. **Explore the API**: Visit http://localhost:8000/api/docs
2. **Read the full README**: See [README.md](README.md) for detailed documentation
3. **Review API docs**: See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for all endpoints
4. **Configure providers**: Set up your preferred STT provider
5. **Test workflows**: Walk through the complete transcription workflow
6. **Deploy**: Use Docker Compose for production deployment

---

## Useful Commands

### Database
```bash
# Access PostgreSQL
psql -U postgres autocaptions

# View tables
\dt

# View table structure
\d table_name

# Exit
\q
```

### Celery
```bash
# View active tasks
celery -A app.workers.celery_app inspect active

# Purge queue
celery -A app.workers.celery_app purge

# View stats
celery -A app.workers.celery_app inspect stats
```

### Redis
```bash
# Connect to Redis CLI
redis-cli

# View all keys
KEYS *

# Clear database
FLUSHDB

# Exit
exit
```

### Logging
```bash
# View application logs
tail -f logs/app.log

# View error logs
tail -f logs/error.log

# Combined with grep
tail -f logs/app.log | grep ERROR
```

---

## Configuration for Different Providers

### Whisper (Cloud-based - Recommended for beginners)
```env
STT_PROVIDER=whisper
OPENAI_API_KEY=sk-... # Get from https://platform.openai.com/api-keys
WHISPER_MODEL=base   # tiny, base, small, medium, large
```

### AssemblyAI (Fast with speaker detection)
```env
STT_PROVIDER=assemblyai
ASSEMBLYAI_API_KEY=...  # Get from https://www.assemblyai.com/
```

### Vosk (Offline, requires model download)
```env
STT_PROVIDER=vosk
VOSK_MODEL_PATH=/path/to/vosk/models/en/model-en-us-0.22
```
Download model: https://alphacephei.com/vosk/models

### Coqui (Open source, self-hosted)
```env
STT_PROVIDER=coqui
# Requires: pip install coqui-stt
```

---

## Performance Tips

1. **Use Whisper API** - Fastest results, no local GPU needed
2. **Enable DEBUG=false** - Production mode improves performance
3. **Scale Celery workers** - Run multiple workers:
   ```bash
   celery -A app.workers.celery_app worker --concurrency=4
   ```
4. **Database indexing** - Already configured for main queries
5. **Connection pooling** - Configured by default (10 connections)

---

## Support & Help

### Logs Location
- **App logs**: `logs/app.log`
- **Error logs**: `logs/error.log`
- **Celery logs**: Console output

### Debug Mode
Enable verbose logging:
```bash
# In .env
DEBUG=true

# Or in code
app.debug = True
```

### Check Component Status
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Readiness check  
curl http://localhost:8000/api/v1/health/ready

# Database status
psql -U postgres -c "SELECT version();"

# Redis status
redis-cli PING

# FFmpeg status
ffmpeg -version
```

---

**Last Updated**: 2024
**Version**: 1.0.0
**Python**: 3.11+
