#!/bin/bash

# Auto Captions Python Backend - Setup Script
# This script sets up the Python backend environment

set -e

echo "🚀 Starting Auto Captions Python Backend Setup..."

# Check Python version
python_version=$(python --version 2>&1 | grep -oP '\d+\.\d+')
echo "✓ Python version: $python_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

# Create directories
echo "📁 Creating necessary directories..."
mkdir -p logs uploads temp alembic/versions

# Database setup
echo "🗄️  Setting up database..."
if ! command -v psql &> /dev/null; then
    echo "⚠️  PostgreSQL not found. Please install PostgreSQL and ensure it's in PATH."
    exit 1
fi

createdb autocaptions 2>/dev/null || echo "✓ Database 'autocaptions' already exists"

# Run migrations
echo "📊 Running database migrations..."
alembic upgrade head

# Environment file
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
else
    echo "✓ .env file already exists"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env with your configuration"
echo "2. Start FastAPI: uvicorn app.main:app --reload"
echo "3. Start Celery: celery -A app.workers.celery_app worker --loglevel=info"
echo "4. Visit http://localhost:8000/api/docs"
echo ""
