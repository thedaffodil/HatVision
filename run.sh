#!/bin/bash

# Arabic Calligraphy Extractor - Easy Run Script

set -e

echo "Arabic Calligraphy Extractor"
echo "================================"
echo ""

# Color definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Virtual environment check
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}Virtual environment created${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check and install dependencies
if [ ! -f "venv/.dependencies_installed" ]; then
    echo "Installing dependencies..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    touch venv/.dependencies_installed
    echo -e "${GREEN}Dependencies installed${NC}"
fi

# .env file check
if [ ! -f ".env" ]; then
    echo -e "${RED}.env file not found!${NC}"
    echo ""
    echo "Please create a .env file:"
    echo "  1. cp .env.example .env"
    echo "  2. Edit .env file and add your API key"
    echo ""
    exit 1
fi

# Input directory check
if [ ! -d "data/input" ] || [ -z "$(ls -A data/input 2>/dev/null)" ]; then
    echo -e "${YELLOW}data/input/ folder is empty!${NC}"
    echo "Please copy images to be analyzed to the data/input/ folder."
    echo ""
    read -p "Do you want to continue? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Run the program
echo ""
echo "Starting program..."
echo ""

python main.py "$@"

echo ""
echo -e "${GREEN}Processing completed!${NC}"
echo "Results are in the data/output/ folder"
