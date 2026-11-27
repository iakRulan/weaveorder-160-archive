#!/usr/bin/env bash
# 新解压后一键启动网页演示：建虚拟环境、按需装依赖、导入证据、启动服务。不需要 .env。
# 依赖已齐时不联网；上次 pip 中断或预建的空 venv 会在本次补装。
set -euo pipefail
cd "$(dirname "$0")/.."
PORT="${1:-8000}"
PY=.venv-local/bin/python
if [ ! -x "$PY" ]; then
  python3 -m venv .venv-local
fi
if ! "$PY" -c "import fastapi, uvicorn, pydantic, httpx, openai, dotenv" >/dev/null 2>&1; then
  echo "检测到依赖缺失，正在安装 requirements.txt …"
  "$PY" -m pip install -q -r requirements.txt
  "$PY" -c "import fastapi, uvicorn, pydantic, httpx, openai, dotenv" \
    || { echo "依赖仍不完整，请检查网络后重新运行本脚本。" >&2; exit 1; }
fi
exec "$PY" scripts/demo_server.py --port "$PORT"
