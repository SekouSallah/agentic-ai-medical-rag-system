#!/usr/bin/env bash
set -euo pipefail

# Setup, install dependencies, populate DB, run verification and evaluation
# Usage: ./scripts/setup_and_test.sh [--use-groq]

USE_GROQ=false
if [ "${1:-}" = "--use-groq" ]; then
  USE_GROQ=true
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "== Medical RAG Agentic System - Setup & Test =="

PYTHON=python3
if ! command -v $PYTHON &> /dev/null; then
  echo "python3 not found"
  exit 1
fi

# Create virtualenv
if [ ! -d ".venv" ]; then
  echo "Creating virtual environment (.venv)"
  $PYTHON -m venv .venv
fi

# Activate
# shellcheck disable=SC1091
source .venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
if [ -f requirements.txt ]; then
  pip install -r requirements.txt
else
  pip install -e .
fi

# Ensure .env exists
if [ ! -f .env ]; then
  echo "Creating .env from template"
  cp .env .env.local
  echo "Please edit .env.local and set GROQ_API_KEY then rename to .env"
  exit 1
fi

# Ensure GROQ key present
if ! grep -q "GROQ_API_KEY=" .env || grep -q "GROQ_API_KEY=$" .env; then
  echo "GROQ_API_KEY not set in .env. Edit .env and add GROQ_API_KEY."
  exit 1
fi

# Create data directories
mkdir -p data logs

# Populate DB and vector store
echo "Populating database and vector store..."
python3 scripts/load_data.py

# Run verification
echo "Running verification script..."
python3 verify_system.py || true

# Run headless evaluation
echo "Running evaluation (20 queries)..."
python3 scripts/run_evaluation.py

echo "Setup & test complete. Results: data/evaluation_results.json"

# Deactivate
deactivate || true
