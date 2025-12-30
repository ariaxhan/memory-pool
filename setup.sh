#!/bin/bash
# Setup script for Synthesis Pool

echo "Setting up Synthesis Pool..."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create directory structure
echo "Creating directory structure..."
mkdir -p data
mkdir -p raw/journals
mkdir -p visualizations

# Make pool.py executable
chmod +x pool.py

echo ""
echo "✓ Setup complete!"
echo ""
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To get started, try:"
echo "  python pool.py observe"
echo "  python pool.py feed --help"

