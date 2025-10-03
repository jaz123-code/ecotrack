#!/bin/bash

# EcoTrack Local Deployment Script
set -e

echo "🚀 Starting EcoTrack deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3 is not installed. Please install Python 3.8 or higher.${NC}"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}📦 Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${YELLOW}🔧 Activating virtual environment...${NC}"
source venv/bin/activate

# Install/upgrade pip
echo -e "${YELLOW}📦 Upgrading pip...${NC}"
pip install --upgrade pip

# Install dependencies (with error handling for ML packages)
echo -e "${YELLOW}📦 Installing dependencies...${NC}"
if pip install -r requirements.txt; then
    echo -e "${GREEN}✅ All dependencies installed successfully${NC}"
else
    echo -e "${YELLOW}⚠️  Some ML packages failed. Trying with lighter requirements...${NC}"
    
    # Create a lighter requirements file without problematic packages
    cat > requirements_light.txt << 'EOF'
flask==2.3.3
flask-sqlalchemy==3.0.5
flask-login==0.6.3
flask-wtf==1.1.1
werkzeug==2.3.7
sqlalchemy==2.0.23
pandas==2.2.2
numpy==1.26.4
plotly==5.19.0
matplotlib==3.8.4
requests==2.31.0
beautifulsoup4==4.12.3
python-dotenv==1.0.1
email-validator==2.1.1
bcrypt==4.1.2
pillow==10.3.0
opencv-python-headless==4.10.0.84
easyocr==1.7.0
EOF
    
    if pip install -r requirements_light.txt; then
        echo -e "${GREEN}✅ Light dependencies installed successfully${NC}"
        echo -e "${YELLOW}⚠️  Some AI features may be limited${NC}"
    else
        echo -e "${RED}❌ Failed to install dependencies${NC}"
        exit 1
    fi
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}📝 Creating .env file from template...${NC}"
    cp .env.example .env
    
    # Generate a secure secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    echo "SECRET_KEY=$SECRET_KEY" >> .env
    
    echo -e "${YELLOW}🔑 Auto-generated SECRET_KEY in .env file${NC}"
fi

# Create necessary directories
echo -e "${YELLOW}📁 Creating necessary directories...${NC}"
mkdir -p logs
mkdir -p app/static/uploads
mkdir -p backups

# Set environment variables
export FLASK_ENV=production

# Initialize database
echo -e "${YELLOW}🗃️ Initializing database...${NC}"
python3 -c "
from main import create_app
from app.models.user import db

app = create_app()
with app.app_context():
    db.create_all()
    print('✅ Database initialized successfully')
    
    # Check if we have any users
    from app.models.user import User
    user_count = User.query.count()
    print(f'👥 Users in database: {user_count}')
"

# Start the application
echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo -e "${GREEN}🌐 Starting EcoTrack application...${NC}"
echo -e "${GREEN}📊 Application will be available at: http://localhost:5000${NC}"
echo -e "${YELLOW}⏹️  Press Ctrl+C to stop the server${NC}"
echo ""
echo -e "${YELLOW}💡 First time setup:${NC}"
echo -e "${YELLOW}   1. Visit http://localhost:5000/register to create your first account${NC}"
echo -e "${YELLOW}   2. Then login and start tracking your carbon footprint!${NC}"
echo ""

# Run the application
python3 run_production.py