#!/usr/bin/env bash
# Partnership Mirror — Universal Offline Web Sanctuary Launcher (All for All / CC BY-SA 4.0)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ -z "${OLLAMA_MODELS:-}" ] && [ -d "/Volumes/LaCie 2T" ]; then
  export OLLAMA_MODELS="/Volumes/LaCie 2T/Local_LLM_Vault"
  mkdir -p "$OLLAMA_MODELS"
fi

export OLLAMA_FLASH_ATTENTION="1"
export OLLAMA_KV_CACHE_TYPE="q8_0"

if ! curl -sf http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "Starting local Ollama engine..."
  nohup ollama serve >/tmp/ollama_partnership.log 2>&1 &
  for _ in {1..20}; do
    if curl -sf http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
      break
    fi
    sleep 0.5
  done
fi

echo "Opening Partnership Mirror Web Sanctuary at http://127.0.0.1:8765 ..."
if command -v open >/dev/null 2>&1; then
  open "http://127.0.0.1:8765" >/dev/null 2>&1 || true
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://127.0.0.1:8765" >/dev/null 2>&1 || true
fi

exec python3 "$SCRIPT_DIR/partnership_mirror_app.py"
