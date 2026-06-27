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
    # Prefer system python3; if user set pyenv local, use that
    PYTHON=python3
    if command -v pyenv &> /dev/null && [ -f ".python-version" ]; then
        PYTHON=$(pyenv which python)
    fi
    $PYTHON -m venv .venv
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
    uv pip install -e . || true
else
    echo "✓ Using pip for installation..."
    pip install -r requirements.txt || {
        echo "\n⚠ Dependency installation failed. Common fixes:\n - Use Python 3.11/3.12 (pyenv recommended)\n - If on macOS/arm, install faiss via conda: conda install -c conda-forge faiss\n - Retry after commenting 'faiss-cpu' in requirements.txt\n"
        exit 1
    }
fi

# Advise about optional packages
cat <<'EOF'
Note: 'faiss-cpu' is optional and may fail to install on macOS/arm or CPython 3.14.
If you encounter build/wheel errors, either install faiss via conda or comment the faiss line in requirements.txt and re-run this script.
EOF

# Create necessary directories
echo "✓ Creating data directories..."
mkdir -p data logs

# Create .env if not exists
if [ ! -f ".env" ]; then
    echo "✓ Creating .env.local from template"
    cp .env .env.local
    echo "⚠ Edit .env.local and set GROQ_API_KEY, then save as .env"
else
    echo "✓ .env already exists"
fi

echo ""
echo "=================================="
echo "✓ Installation Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and set GROQ_API_KEY"
echo "2. Run: python verify_system.py"
echo "3. Run: python main.py"
echo ""
