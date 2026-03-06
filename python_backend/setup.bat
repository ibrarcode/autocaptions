@echo off
REM Auto Captions Python Backend - Setup Script for Windows

setlocal enabledelayedexpansion

echo 🚀 Starting Auto Captions Python Backend Setup...

REM Check Python version
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.11+ and add to PATH
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python version: %PYTHON_VERSION%

REM Create virtual environment
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
) else (
    echo ✓ Virtual environment already exists
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1

REM Install dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt >nul 2>&1

REM Create directories
echo 📁 Creating necessary directories...
if not exist "logs" mkdir logs
if not exist "uploads" mkdir uploads
if not exist "temp" mkdir temp
if not exist "alembic\versions" mkdir alembic\versions

REM Check PostgreSQL
echo 🗄️  Checking PostgreSQL...
psql --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  PostgreSQL not found. Please install PostgreSQL 13+ and ensure psql is in PATH
    echo.
    echo To fix:
    echo 1. Install PostgreSQL from https://www.postgresql.org/download/windows/
    echo 2. Add C:\Program Files\PostgreSQL\15\bin to Windows PATH
    echo 3. Restart this script
    pause
    exit /b 1
)

REM Create database
echo Creating database...
psql -U postgres -tc "SELECT 1 FROM pg_database WHERE datname = 'autocaptions'" | findstr /C:"1" >nul
if errorlevel 1 (
    echo 📊 Creating 'autocaptions' database...
    psql -U postgres -c "CREATE DATABASE autocaptions;"
) else (
    echo ✓ Database 'autocaptions' already exists
)

REM Run migrations
echo Applying migrations...
alembic upgrade head

REM Environment file
if not exist ".env" (
    echo 📝 Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please edit .env file with your configuration
) else (
    echo ✓ .env file already exists
)

echo.
echo ✅ Setup complete!
echo.
echo 📋 Next steps:
echo 1. Edit .env with your configuration
echo 2. Start FastAPI:   uvicorn app.main:app --reload
echo 3. Start Celery:    celery -A app.workers.celery_app worker --loglevel=info
echo 4. Visit http://localhost:8000/api/docs
echo.
pause
