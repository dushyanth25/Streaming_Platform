#!/usr/bin/env bash
# Run AICoGOV backend
cd "$(dirname "$0")"
[ -d .venv ] && . .venv/bin/activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
