#!/bin/bash

# EcoTrack Deployment Script
echo "🚀 Setting up EcoTrack..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
echo "Please update .env with your actual API keys"

# Initialize database
python -c "
from main import create_app
from app.models.user import db
app = create_app()
with app.app_context():
    db.create_all()
    print('Database initialized successfully')
"

echo "✅ Setup complete! Run 'python main.py' to start the application"