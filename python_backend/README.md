# Auto Captions - Python/FastAPI Backend

Production-ready Python/FastAPI backend for the YouTube Shorts / TikTok-style Auto Caption Generator platform.

## Features

### Core Capabilities
- **Multi-Provider Speech-to-Text**: Support for Whisper, AssemblyAI, Vosk, and Coqui STT
- **Intelligent Caption Generation**: Template-based caption formatting with emoji enhancement and story arcs
- **Video Processing**: Automatic audio extraction, format detection, and metadata collection
- **Async Processing**: Celery-based background job processing with Redis broker
- **Database Persistence**: PostgreSQL with SQLAlchemy ORM and declarative migrations
- **User Management**: JWT authentication with secure password hashing (bcrypt)
- **Rate Limiting**: Redis-backed request throttling
- **File Management**: Organized storage with automatic cleanup and validation
- **Subtitle Export**: SRT, VTT, and JSON format support

### Architecture
- **Clean Separation**: Controllers → Services → Repositories (SQLAlchemy models)
- **Strategy Pattern**: Pluggable transcription provider interface
- **Async/Await**: Native Python async/await for concurrent operations
- **Celery Workers**: Distributed task processing with Celery + Redis
- **Pydantic Validation**: Strong runtime validation with Pydantic v2
- **Docker-Ready**: Multi-stage Dockerfile and Docker Compose orchestration
- **Comprehensive Logging**: Structured logging with file and console handlers

### API Capabilities
- RESTful API with consistent response format
- 30+ endpoints covering all platform features
- Comprehensive error handling with custom exception hierarchy
- Pagination support for list endpoints
- Health checks and readiness probes
- OpenAPI/Swagger documentation (optional)

## Technology Stack

### Core Framework
- **FastAPI** 0.104.1 - Modern async web framework
- **Uvicorn** 0.24.0 - ASGI server
- **Pydantic** 2.5.0 - Data validation

### Database & ORM
- **PostgreSQL** 15+ - Relational database
- **SQLAlchemy** 2.0.23 - ORM with async support
- **Alembic** 1.13.0 - Database migrations
- **psycopg2** 2.9.9 - PostgreSQL adapter

### Authentication & Security
- **python-jose** 3.3.0 - JWT token handling
- **passlib** 1.7.4 - Password hashing library
- **python-multipart** 0.0.6 - Form data parsing

### Task Queue
- **Celery** 5.3.4 - Distributed task queue
- **Redis** 5.0.1 - Message broker & cache

### Audio/Video Processing
- **FFmpeg** (system dependency) - Audio extraction and format conversion
- **python-ffmpeg** 1.0.16 - FFmpeg Python wrapper

### Speech Recognition
- **openai** - Whisper API client
- **requests** 2.31.0 - HTTP client for AssemblyAI
- **vosk** - Offline speech recognition
- **coqui-stt** - Open-source speech-to-text

### Utilities
- **python-dotenv** 1.0.0 - Environment variable management
- **python-multipart** - File upload handling

## Project Structure

```
python_backend/
├── app/
│   ├── core/
│   │   ├── config.py          # Pydantic BaseSettings configuration
│   │   ├── security.py        # JWT token utilities, password hashing
│   │   └── logging.py         # Centralized logging configuration
│   ├── db/
│   │   ├── base.py            # SQLAlchemy engine, SessionLocal, get_db
│   │   └── models/
│   │       └── __init__.py    # 7 declarative models with relationships
│   ├── routes/
│   │   ├── auth.py            # User registration, login, profile
│   │   ├── projects.py        # Project CRUD operations
│   │   ├── media.py           # Media file upload and management
│   │   ├── transcriptions.py  # Transcription retrieval and status
│   │   ├── captions.py        # Caption generation and export
│   │   ├── health.py          # Health and readiness checks
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── user.py            # User request/response schemas
│   │   ├── project.py         # Project schemas
│   │   ├── media.py           # MediaFile schemas
│   │   ├── transcription.py   # Transcription schemas
│   │   └── caption.py         # Caption and Template schemas
│   ├── services/
│   │   ├── transcription/
│   │   │   ├── base.py        # Abstract TranscriptionProvider interface
│   │   │   ├── whisper.py     # OpenAI Whisper provider
│   │   │   ├── assemblyai.py  # AssemblyAI provider with polling
│   │   │   ├── vosk.py        # Vosk offline provider
│   │   │   └── coqui.py       # Coqui STT provider
│   │   ├── caption.py         # Caption formatting and template application
│   │   ├── storage.py         # File upload, storage, and cleanup
│   │   └── __init__.py
│   ├── utils/
│   │   ├── exceptions.py      # Custom exception classes
│   │   ├── ffmpeg_helper.py   # FFmpeg wrapper functions
│   │   ├── srt_generator.py   # Subtitle format generators
│   │   └── response.py        # Response model standardization
│   ├── workers/
│   │   ├── celery_app.py      # Celery app initialization
│   │   └── tasks.py           # Celery task definitions
│   └── main.py                # FastAPI app initialization
├── alembic/                   # Database migrations (Auto-generated)
├── migrations/                # Manual migration scripts (optional)
├── Dockerfile                 # Multi-stage production image
├── docker-compose.yml         # Development compose setup
├── docker-compose.prod.yml    # Production compose setup
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variable template
├── .dockerignore             # Docker build exclusions
└── README.md                 # This file
```

## Getting Started

### Prerequisites
- **Python** 3.11+
- **PostgreSQL** 13+
- **Redis** 6.0+
- **FFmpeg** (for audio extraction)
- **Docker & Docker Compose** (for containerized deployment)

### Local Development Setup

#### 1. Clone and Setup Environment
```bash
cd python_backend

# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# At minimum, set:
# - DATABASE_URL
# - SECRET_KEY
# - OPENAI_API_KEY (or other provider keys)
```

#### 2. Create Virtual Environment
```bash
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Initialize Database
```bash
# Generate migrations from models (first time)
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

#### 5. Start Services (Development)
```bash
# Terminal 1: FastAPI application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Celery worker
celery -A app.workers.celery_app worker --loglevel=info

# Terminal 3: Celery beat (optional, for periodic tasks)
celery -A app.workers.celery_app beat --loglevel=info

# Make sure PostgreSQL and Redis are running
```

#### 6. Access the Application
- **API Documentation**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/api/v1/health
- **Root Endpoint**: http://localhost:8000

### Docker Deployment

#### Development with Docker Compose
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Run migrations
docker-compose exec app alembic upgrade head

# Stop services
docker-compose down
```

#### Production with Docker Compose
```bash
# Copy production environment
cp .env.example .env.prod

# Update .env.prod with production values

# Start production stack
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Scale workers if needed
docker-compose -f docker-compose.prod.yml up -d --scale celery_worker=3
```

## Configuration

All configuration is managed through environment variables (see `.env.example`):

### Application Settings
- `APP_NAME` - Application name
- `VERSION` - App version
- `ENVIRONMENT` - Environment (development/production)
- `DEBUG` - Debug mode flag

### Database
- `DATABASE_URL` - PostgreSQL connection string
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

### Authentication
- `SECRET_KEY` - JWT secret key (min 32 chars, change in production!)
- `ALGORITHM` - JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiry time (default: 30)
- `REFRESH_TOKEN_EXPIRE_DAYS` - Refresh token expiry (default: 7)

### File Upload
- `MAX_FILE_SIZE` - Max upload size in bytes (default: 5GB)
- `UPLOAD_DIR` - Upload storage directory
- `TEMP_DIR` - Temporary file directory
- `ALLOWED_FORMATS` - Allowed video formats (comma-separated)

### Speech-to-Text Providers
- `STT_PROVIDER` - Default provider (whisper/assemblyai/vosk/coqui)
- `OPENAI_API_KEY` - OpenAI API key for Whisper
- `ASSEMBLYAI_API_KEY` - AssemblyAI API key
- `VOSK_MODEL_PATH` - Path to Vosk model directory
- `WHISPER_MODEL` - Whisper model size (tiny/base/small/medium/large)

### Redis & Celery
- `REDIS_URL` - Redis connection string
- `CELERY_BROKER_URL` - Celery broker URL
- `CELERY_RESULT_BACKEND` - Celery result backend

### CORS & Security
- `CORS_ORIGINS` - Allowed CORS origins (comma-separated)
- `ENABLE_AUTHENTICATION` - Enable JWT auth requirement
- `ENABLE_RATE_LIMITING` - Enable rate limiting
- `ENABLE_DOCS` - Enable API documentation endpoints

## API Endpoints

### Authentication (30 endpoints total)

**Auth Endpoints:**
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `GET /api/v1/auth/me` - Get current user profile
- `PATCH /api/v1/auth/me` - Update user profile
- `POST /api/v1/auth/refresh` - Refresh access token

**Projects:**
- `POST /api/v1/projects` - Create project
- `GET /api/v1/projects` - List user's projects
- `GET /api/v1/projects/{project_id}` - Get project details
- `PATCH /api/v1/projects/{project_id}` - Update project
- `DELETE /api/v1/projects/{project_id}` - Delete project

**Media Files:**
- `POST /api/v1/media/upload` - Upload media file
- `GET /api/v1/media` - List media in project
- `GET /api/v1/media/{media_id}` - Get media details
- `DELETE /api/v1/media/{media_id}` - Delete media file

**Transcriptions:**
- `POST /api/v1/transcriptions/{media_id}/start` - Start transcription job
- `GET /api/v1/transcriptions/{media_id}` - Get transcription text
- `GET /api/v1/transcriptions/{media_id}/status` - Get job status
- `DELETE /api/v1/transcriptions/{transcription_id}` - Delete transcription

**Captions:**
- `GET /api/v1/captions/templates` - List caption templates
- `POST /api/v1/captions/{transcription_id}/apply` - Apply template
- `GET /api/v1/captions/{transcription_id}/export` - Export as SRT/VTT/JSON
- `GET /api/v1/captions/{caption_id}` - Get caption details
- `DELETE /api/v1/captions/{caption_id}` - Delete caption

**Health:**
- `GET /api/v1/health` - Health status
- `GET /api/v1/health/ready` - Readiness check

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for detailed endpoint documentation with examples.

## Database Schema

### Models (7 tables with relationships)

**User**
- id, email (unique), username (unique), password, first_name, last_name, is_active
- Relationships: projects (cascade delete)

**Project**
- id, name, description, user_id (FK), created_at, updated_at
- Relationships: user, media_files (cascade delete)

**MediaFile**
- id, filename, mime_type, file_size, duration, width, height, status
- upload_path, thumbnail_path, error_message, user_id (FK), project_id (FK)
- Relationships: project, transcriptions (cascade delete)

**Transcription**
- id, media_file_id (FK), user_id (FK), provider, status, raw_text (Text)
- confidence, processing_time, error_message, created_at, updated_at
- Relationships: media_file, segments (cascade delete), captions (cascade delete)

**Segment**
- id, transcription_id (FK), start_time, end_time, text (Text), confidence, speaker, order

**Caption**
- id, transcription_id (FK cascade), template_id (FK), content (Text), format
- export_path, status, created_at, updated_at
- Relationships: transcription, template

**Template**
- id, name (unique), description, pattern (Text), is_active, is_default
- icon, tags, created_at, updated_at
- Relationships: captions (to caption_template_items)

## Transcription Providers

### Strategy Pattern Architecture
Each provider implements the `TranscriptionProvider` abstract interface:

```python
class TranscriptionProvider(ABC):
    @abstractmethod
    async def transcribe(self, audio_path: str) -> TranscriptionResult:
        pass
    
    @abstractmethod
    def validate_config(self) -> bool:
        pass
```

### Supported Providers

**1. Whisper (OpenAI)**
- Fastest results, 99% accuracy
- Supports 99+ languages
- Costs: ~$0.02 per minute
- Cloud-based (requires API key)

**2. AssemblyAI**
- High accuracy with word-level timing
- Real-time speaker identification
- Costs: ~$0.005 per minute
- Cloud-based (requires API key)

**3. Vosk (Offline)**
- No internet required
- Fast processing on local hardware
- Limited accuracy on background noise
- Memory efficient (~200MB per model)

**4. Coqui STT (Open Source)**
- Completely open source
- Self-hosted, private transcription
- Moderate accuracy, memory intensive
- No external dependencies

### Provider Configuration

Set in `.env`:
```bash
STT_PROVIDER=whisper  # or assemblyai, vosk, coqui

# Whisper
OPENAI_API_KEY=sk-...

# AssemblyAI
ASSEMBLYAI_API_KEY=...

# Vosk
VOSK_MODEL_PATH=/path/to/vosk/model

# Coqui
# Ensure coqui-stt is installed and in PATH
```

## Security

### Built-in Security Features
- **JWT Authentication**: All endpoints except health checks require valid JWT
- **Password Hashing**: bcrypt with salting
- **CORS Protection**: Configurable allowed origins
- **Rate Limiting**: Redis-backed request throttling
- **Input Validation**: Pydantic models for all endpoints
- **SQL Injection Prevention**: SQLAlchemy parameterized queries
- **XSS Protection**: JSON responses, no inline scripts
- **HTTPS Ready**: For production, use reverse proxy (Nginx)

### Production Checklist
- [ ] Change `SECRET_KEY` to a long random string
- [ ] Set `DEBUG=false` in production
- [ ] Configure `CORS_ORIGINS` with actual domains
- [ ] Use strong, unique database password
- [ ] Enable HTTPS on reverse proxy
- [ ] Set up regular database backups
- [ ] Monitor logs and error rates
- [ ] Use environment-specific `.env` files
- [ ] Rotate API keys regularly

## Logging

Logs are written to:
- **Console**: INFO and above (development)
- **File**: `logs/app.log` - All logs
- **Error File**: `logs/error.log` - Errors only
- **Database Queries**: Verbose in debug mode

Format: `[%(asctime)s] %(name)s - %(levelname)s - %(message)s`

Configure logging level in `app/core/logging.py`.

## Performance Optimization

### Database
- Connection pooling (10 connections, max overflow 20)
- Indexes on frequently queried columns (user_id, status, created_at)
- Efficient pagination with LIMIT/OFFSET

### Caching
- Redis caching layer (configured via Celery)
- Session management
- Background task queue with Celery

### Async Processing
- All I/O operations are non-blocking
- Transcription jobs run asynchronously in Celery workers
- File uploads handled concurrently

### File Management
- Automatic cleanup of temporary files
- Organized storage structure (user_id/project_id/media)
- Image thumbnail generation (optional future feature)

## Testing

Create tests in `tests/` directory:
```python
# tests/test_auth.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_register():
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "username": "testuser",
        "password": "securepass123",
        "first_name": "Test",
        "last_name": "User",
    })
    assert response.status_code == 201
    assert "access_token" in response.json()
```

Run tests:
```bash
pytest tests/ -v
pytest tests/ --cov=app  # With coverage
```

## Troubleshooting

### Database Connection Issues
```bash
# Test connection
psql postgresql://user:pass@localhost/autocaptions

# Check migrations
alembic current
alembic history

# Reset database (dev only)
alembic downgrade base
dropdb autocaptions
createdb autocaptions
alembic upgrade head
```

### Celery Issues
```bash
# Check worker status
celery -A app.workers.celery_app inspect active

# Purge queue (caution!)
celery -A app.workers.celery_app purge

# View Redis keys
redis-cli KEYS "celery*"
```

### FFmpeg Issues
```bash
# Verify FFmpeg installation
ffmpeg -version
ffprobe -version

# Check if audio extraction works
ffmpeg -i input.mp4 -q:a 0 -map a -ac 1 -ar 16000 output.wav
```

## Contributing

When adding new features:
1. Follow existing code structure and patterns
2. Add type hints to all functions
3. Update docstrings with parameters and returns
4. Test new endpoints thoroughly
5. Update API documentation
6. Keep migrations clean and isolated per feature

## License

[Specify your license here]

## Support

For issues, questions, or suggestions:
- GitHub Issues: [Link]
- Email: [Support email]
- Documentation: [Link to docs]

---

**Last Updated**: 2024
**Python Version**: 3.11+
**FastAPI Version**: 0.104.1+
