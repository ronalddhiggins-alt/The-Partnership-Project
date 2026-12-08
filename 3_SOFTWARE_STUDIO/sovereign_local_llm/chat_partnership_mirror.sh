#!/usr/bin/env bash
# Partnership Mirror — ~20W Offline Local LLM Terminal Launcher (All for All / CC BY-SA 4.0)
set -euo pipefail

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

echo ""
echo "=========================================================="
echo "  Partnership Mirror (Offline ~20W Local LLM)"
echo "  Model Vault: ${OLLAMA_MODELS:-Default Ollama Folder}"
echo "  Type /bye to exit at any time."
echo "=========================================================="
echo ""

exec ollama run partnership-mirror
