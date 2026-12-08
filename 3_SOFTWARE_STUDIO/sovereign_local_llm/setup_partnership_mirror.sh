#!/usr/bin/env bash
# Partnership Mirror — 1-Click Setup Script (All for All / CC BY-SA 4.0)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama is not installed yet."
  echo "Install it free from https://ollama.com (or on Mac: brew install ollama), then re-run this script."
  exit 1
fi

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

echo "1/2 Pulling compact open-source model (llama3.2:3b, ~2.0 GB)..."
ollama pull llama3.2:3b

echo "2/2 Creating your local partnership-mirror model..."
ollama create partnership-mirror -f "$SCRIPT_DIR/Partnership_Mirror.Modelfile"

echo ""
echo "Setup complete! Launch your offline Partnership Mirror anytime with:"
echo "  $SCRIPT_DIR/launch_partnership_mirror_web.sh"
