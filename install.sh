#!/bin/bash

# Medical RAG Agentic System - Installation Script

set -e

echo "=================================="
echo "Medical RAG Agentic System"
echo "Installation Script"
echo "=================================="

# Check Python version
echo "✓ Checking Python version..."
python3 --version

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo "✓ Creating virtual environment..."
    python3.10 -m venv .venv
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "✓ Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "✓ Installing dependencies..."
pip install --upgrade pip setuptools wheel

# Install with uv (if available) or pip
if command -v uv &> /dev/null; then
    echo "✓ Using uv for faster installation..."
    uv pip install -e .
else
    echo "✓ Using pip for installation..."
    pip install -e .
fi

# Create necessary directories
echo "✓ Creating data directories..."
mkdir -p data logs

# Create .env if not exists
if [ ! -f ".env" ]; then
    echo "✓ Creating .env file..."
    cp .env .env.backup
    echo "⚠ Please configure .env with your OpenAI API key"
else
    echo "✓ .env already exists"
fi

echo ""
echo "=================================="
echo "✓ Installation Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Configure your OpenAI API key in .env"
echo "2. Run: python verify_system.py"
echo "3. Run: python main.py"
echo ""
