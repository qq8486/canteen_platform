#!/usr/bin/env bash
# 一键启动（Linux / macOS / GitHub Codespaces）
set -e
cd "$(dirname "$0")"
pip install -r requirements.txt
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
