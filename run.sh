#!/bin/sh
# Sets up a virtual environment and starts the web interface on http://localhost:8501
set -e
cd "$(dirname "$0")"
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q -r requirements.txt
venv/bin/streamlit run app.py
