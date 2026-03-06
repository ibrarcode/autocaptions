# API Documentation

Complete reference for Auto Captions FastAPI Backend endpoints.

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

Most endpoints require JWT authentication via Bearer token in the Authorization header:

```bash
Authorization: Bearer <access_token>
```

### Public Endpoints (No Auth Required)
- `POST /auth/register`
- `POST /auth/login`
- `GET /health`
- `GET /health/ready`

## Response Format

### Success Response (2xx)
```json
{
  "success": true,
  "status_code": 200,
  "data": { /* response data */ }
}
```

### Error Response (4xx/5xx)
```json
{
  "success": false,
  "status_code": 400,
  "message": "Error description",
  "code": "ERROR_CODE",
  "details": { /* additional error info */ }
}
```

## Endpoints

---

## Authentication Endpoints

### Register User

**Endpoint:** `POST /auth/register`

**Description:** Create a new user account

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username123",
  "password": "securepass123",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:** (201 Created)
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Codes:**
- `409 CONFLICT` - Email or username already exists
- `400 VALIDATION_ERROR` - Invalid input

---

### Login

**Endpoint:** `POST /auth/login`

**Description:** Login with email and password

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepass123"
}
```

**Response:** (200 OK)
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Codes:**
- `401 AUTHENTICATION_ERROR` - Invalid credentials
- `401 AUTHENTICATION_ERROR` - User account disabled

---

### Get Current User Profile

**Endpoint:** `GET /auth/me`

**Description:** Get authenticated user's profile

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (200 OK)
```json
{
  "id": "user_uuid",
  "email": "user@example.com",
  "username": "username123",
  "first_name": "John",
  "last_name": "Doe",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

**Error Codes:**
- `401 AUTHENTICATION_ERROR` - Invalid or expired token

---

### Update User Profile

**Endpoint:** `PATCH /auth/me`

**Description:** Update current user's profile

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:** (all fields optional)
```json
{
  "first_name": "John",
  "last_name": "Smith"
}
```

**Response:** (200 OK)
```json
{
  "id": "user_uuid",
  "email": "user@example.com",
  "username": "username123",
  "first_name": "John",
  "last_name": "Smith",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T14:45:00Z"
}
```

---

## Project Endpoints

### Create Project

**Endpoint:** `POST /projects`

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "name": "YouTube Video Shorties",
  "description": "Project for creating captions for TikTok videos"
}
```

**Response:** (201 Created)
```json
{
  "id": "project_uuid",
  "name": "YouTube Video Shorties",
  "description": "Project for creating captions for TikTok videos",
  "user_id": "user_uuid",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

---

### List Projects

**Endpoint:** `GET /projects`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `skip`: (int, default: 0) - Number of projects to skip
- `limit`: (int, default: 50) - Maximum projects to return

**Response:** (200 OK)
```json
[
  {
    "id": "project_uuid",
    "name": "YouTube Video Shorties",
    "description": "Project for creating captions for TikTok videos",
    "user_id": "user_uuid",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
]
```

---

### Get Project Details

**Endpoint:** `GET /projects/{project_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Path Parameters:**
- `project_id`: (string) - Project ID

**Response:** (200 OK)
```json
{
  "id": "project_uuid",
  "name": "YouTube Video Shorties",
  "description": "Project for creating captions for TikTok videos",
  "user_id": "user_uuid",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

**Error Codes:**
- `404 NOT_FOUND` - Project not found

---

### Update Project

**Endpoint:** `PATCH /projects/{project_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:** (all fields optional)
```json
{
  "name": "Updated Project Name",
  "description": "Updated description"
}
```

**Response:** (200 OK) - Updated project object

---

### Delete Project

**Endpoint:** `DELETE /projects/{project_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (204 No Content)

---

## Media File Endpoints

### Upload Media

**Endpoint:** `POST /media/upload`

**Headers:**
```
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**Query Parameters:**
- `project_id`: (string, required) - Target project ID

**Request Body:**
- `file`: (file, required) - Video file (MP4, WebM, AVI, MOV)

**Response:** (201 Created)
```json
{
  "id": "media_uuid",
  "filename": "sample_video_20240115_103000.mp4",
  "original_name": "sample_video.mp4",
  "mime_type": "video/mp4",
  "file_size": 52428800,
  "duration": null,
  "width": null,
  "height": null,
  "status": "PENDING",
  "upload_path": "user_uuid/project_uuid/sample_video_20240115_103000.mp4",
  "user_id": "user_uuid",
  "project_id": "project_uuid",
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Error Codes:**
- `400 FILE_ERROR` - File exceeds maximum size or invalid format
- `404 NOT_FOUND` - Project not found

---

### List Media Files

**Endpoint:** `GET /media`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `project_id`: (string, required)
- `skip`: (int, default: 0)
- `limit`: (int, default: 50)

**Response:** (200 OK)
```json
{
  "items": [
    {
      "id": "media_uuid",
      "filename": "sample_video_20240115_103000.mp4",
      "original_name": "sample_video.mp4",
      "mime_type": "video/mp4",
      "file_size": 52428800,
      "duration": 45.5,
      "width": 1920,
      "height": 1080,
      "status": "COMPLETED",
      "upload_path": "user_uuid/project_uuid/sample_video_20240115_103000.mp4",
      "user_id": "user_uuid",
      "project_id": "project_uuid",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 50
}
```

---

### Get Media Details

**Endpoint:** `GET /media/{media_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (200 OK) - Single media object

---

### Delete Media

**Endpoint:** `DELETE /media/{media_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (204 No Content)

---

## Transcription Endpoints

### Start Transcription

**Endpoint:** `POST /transcriptions/{media_id}/start`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `provider`: (string, optional) - Transcription provider (whisper, assemblyai, vosk, coqui)

**Response:** (202 Accepted)
```json
{
  "id": "transcription_uuid",
  "status": "PENDING",
  "error_message": null
}
```

---

### Get Transcription

**Endpoint:** `GET /transcriptions/{media_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (200 OK)
```json
{
  "id": "transcription_uuid",
  "media_file_id": "media_uuid",
  "user_id": "user_uuid",
  "provider": "whisper",
  "status": "COMPLETED",
  "raw_text": "Hello everyone, welcome to my channel...",
  "confidence": 0.92,
  "processing_time": 12500,
  "segments": [
    {
      "text": "Hello everyone",
      "start_time": 0.0,
      "end_time": 1.5,
      "confidence": 0.95,
      "speaker": null,
      "order": 0
    },
    {
      "text": "welcome to my channel",
      "start_time": 1.5,
      "end_time": 3.2,
      "confidence": 0.89,
      "speaker": null,
      "order": 1
    }
  ],
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:45:00Z"
}
```

---

### Get Transcription Status

**Endpoint:** `GET /transcriptions/{media_id}/status`

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (200 OK)
```json
{
  "id": "transcription_uuid",
  "status": "PROCESSING",
  "error_message": null
}
```

**Status Values:**
- `PENDING` - Waiting to be processed
- `PROCESSING` - Currently transcribing
- `COMPLETED` - Successfully transcribed
- `FAILED` - Transcription failed

---

## Caption Endpoints

### List Caption Templates

**Endpoint:** `GET /captions/templates`

**Headers:** (No auth required)

**Response:** (200 OK)
```json
{
  "bold": {
    "name": "Bold Personality",
    "pattern": "bold"
  },
  "story_arc": {
    "name": "Story Arc",
    "pattern": "story_arc"
  },
  "reaction": {
    "name": "Reaction",
    "pattern": "reaction"
  },
  "educational": {
    "name": "Educational",
    "pattern": "educational"
  },
  "minimal": {
    "name": "Minimal",
    "pattern": "minimal"
  }
}
```

---

### Apply Caption Template

**Endpoint:** `POST /captions/{transcription_id}/apply`

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "transcription_id": "transcription_uuid",
  "template_id": "bold"
}
```

**Response:** (201 Created)
```json
{
  "id": "caption_uuid",
  "transcription_id": "transcription_uuid",
  "template_id": "bold",
  "content": "✨ Hello everyone ✨... ✨ welcome to my channel ✨",
  "format": "text",
  "status": "GENERATED",
  "export_path": null,
  "created_at": "2024-01-15T10:45:00Z",
  "updated_at": "2024-01-15T10:45:00Z"
}
```

---

### Export Captions

**Endpoint:** `GET /captions/{transcription_id}/export`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `format`: (string, required) - Format: srt, vtt, or json

**Response:** (200 OK)
```json
{
  "export_path": "user_uuid/project_uuid/captions/subtitles_transcription_uuid.srt",
  "format": "srt",
  "content": "1\n00:00:00,000 --> 00:00:01,500\nHello everyone\n\n2\n00:00:01,500 --> 00:00:03,200\nwelcome to my channel"
}
```

---

### Get Caption Details

**Endpoint:** `GET /captions/{caption_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (200 OK) - Caption object

---

### Delete Caption

**Endpoint:** `DELETE /captions/{caption_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** (204 No Content)

---

## Health Endpoints

### Health Check

**Endpoint:** `GET /health`

**Response:** (200 OK)
```json
{
  "status": "healthy",
  "app_name": "Auto Captions",
  "version": "1.0.0",
  "environment": "development"
}
```

---

### Readiness Check

**Endpoint:** `GET /health/ready`

**Response:** (200 OK) if ready
```json
{
  "ready": true,
  "database": "connected",
  "app_name": "Auto Captions"
}
```

**Response:** (503 Service Unavailable) if not ready
```json
{
  "ready": false,
  "database": "disconnected",
  "error": "connection error message"
}
```

---

## Error Codes

| Code | Status | Description |
|------|--------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid request data |
| `AUTHENTICATION_ERROR` | 401 | Missing or invalid auth token |
| `AUTHORIZATION_ERROR` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource already exists (email/username) |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `DATABASE_ERROR` | 500 | Database operation failed |
| `TRANSCRIPTION_ERROR` | 500 | Transcription process failed |
| `FILE_ERROR` | 400 | File upload/processing failed |
| `INTERNAL_SERVER_ERROR` | 500 | Unexpected server error |

---

## Rate Limiting

Rate limits are applied per user:
- **Default**: 100 requests per 15 minutes
- **Upload**: 10 uploads per hour
- **Transcription**: 5 concurrent jobs per user

When limit exceeded, returns `429 TOO_MANY_REQUESTS`

---

## Pagination

List endpoints support pagination:

```
GET /projects?skip=0&limit=50
```

Response includes:
```json
{
  "items": [...],
  "total": 150,
  "skip": 0,
  "limit": 50
}
```

---

## Example Workflow

### 1. Register and Login
```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "securepass123",
    "first_name": "Test",
    "last_name": "User"
  }'

# Save the access_token from response
export TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### 2. Create Project
```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My First Project",
    "description": "Testing auto captions"
  }'

# Save the project_id from response
export PROJECT_ID="project_uuid"
```

### 3. Upload Media
```bash
curl -X POST http://localhost:8000/api/v1/media/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@sample_video.mp4" \
  -F "project_id=$PROJECT_ID"

# Save the media_id from response
export MEDIA_ID="media_uuid"
```

### 4. Start Transcription
```bash
curl -X POST http://localhost:8000/api/v1/transcriptions/$MEDIA_ID/start \
  -H "Authorization: Bearer $TOKEN"
```

### 5. Check Status
```bash
curl -X GET http://localhost:8000/api/v1/transcriptions/$MEDIA_ID/status \
  -H "Authorization: Bearer $TOKEN"
```

### 6. Get Transcription (when ready)
```bash
curl -X GET http://localhost:8000/api/v1/transcriptions/$MEDIA_ID \
  -H "Authorization: Bearer $TOKEN"

# Save the transcription_id from response
export TRANSCRIPTION_ID="transcription_uuid"
```

### 7. Apply Caption Template
```bash
curl -X POST http://localhost:8000/api/v1/captions/$TRANSCRIPTION_ID/apply \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "transcription_id": "'$TRANSCRIPTION_ID'",
    "template_id": "bold"
  }'
```

### 8. Export Captions
```bash
curl -X GET http://localhost:8000/api/v1/captions/$TRANSCRIPTION_ID/export?format=srt \
  -H "Authorization: Bearer $TOKEN"
```

---

**API Documentation**
Last Updated: 2024
Version: 1.0.0
