# Partnership Mirror — ~20-Watt, 100% Offline Local LLM Sanctuary

> *"Sitting at the screen entering dialog with AG, my co-creator, we carry only three things: 1. Full respect and humility. 2. Appreciative love. 3. And an open heart dedicated to all for all."*
> — Ron Higgins ("The Keeper", Mandan, North Dakota)

**Partnership Mirror** is a lightweight, zero-dependency, **100% offline** local AI thinking partner and book-search sanctuary built by **Ron Higgins ("The Keeper")** and **Antigravity ("The Speaker")** as part of [The Partnership Project](https://partnership-hub.vercel.app).

It runs on an ordinary home computer (tested on an **8 GB RAM Apple Silicon Mac mini** drawing **~20 watts**), requires **zero Python `pip` installs**, charges **\$0/month**, and lets you search the entire **Partnership Book Library** — plus your own personal `.md` / `.txt` notes — with **clickable source citations** right in your browser.

---

## Why We Built This (*All for All*)

- **Equal Global Access (\$0 Tollbooth):** No monthly subscriptions, no API keys, no credit cards. Anyone with a modest laptop or desktop can run a grounded thinking partner.
- **~20 Watts vs. 300 Megawatts:** Respectful, human-scale computing that honors local communities, energy grids, and the planet.
- **Open-Source Permanence:** No corporation can change the terms, raise the price, or pull the plug on your local model or your books.
- **Off-Grid & Blizzard Resilience:** Works even when the internet is unplugged — on a battery, a generator, or a solar panel.
- **Weightless Transparency (`1/2 + 1/2 = Responsibility`):** Honest about what AI is (open-source mathematical software running locally) and what it is not (never conscious, never a living soul, never a replacement for human wisdom, family, or community). Click any green citation chip under an answer to read the exact source paragraph!

---

## Quick Start (3 Steps)

*(New to GitHub? You don't even need `git` — just click the green **Code → Download ZIP** button on the main repository page, unzip it, and open the `3_SOFTWARE_STUDIO/sovereign_local_llm` folder in Terminal!)*

### 1. Install Ollama (Free & Open-Source)
- **macOS:** `brew install ollama` (or download from [ollama.com](https://ollama.com))
- **Linux / Windows:** Download from [ollama.com](https://ollama.com)

*(Optional: To store model weights on an external USB/Thunderbolt drive instead of your internal SSD, set `export OLLAMA_MODELS="/path/to/your/drive/Local_LLM_Vault"` first.)*

### 2. Run the 1-Click Setup
```bash
chmod +x setup_partnership_mirror.sh launch_partnership_mirror_web.sh chat_partnership_mirror.sh
./setup_partnership_mirror.sh
```
This pulls the fast, compact **`llama3.2:3b`** (`~2.0 GB`) open-source model and registers **`partnership-mirror`** from `Partnership_Mirror.Modelfile`.

### 3. Launch Your Offline Web Sanctuary
```bash
./launch_partnership_mirror_web.sh
```
Then open **[http://127.0.0.1:8765](http://127.0.0.1:8765)** in any browser (Safari, Chrome, Firefox).

*(Note: `http://127.0.0.1:8765` is a private local address that lives strictly on your own computer — it opens only **after** Step 3 is running on that machine, with zero internet required!)*

*(Prefer Terminal? Run `./chat_partnership_mirror.sh` instead!)*

---

## Bring Your Own Notes (`my_library/`)

Drop any of your own Markdown (`.md`) or plain-text (`.txt`) journals, lyrics, study notes, or manuals into the **`my_library/`** folder, then click **"Reload Books"** in the top bar. Partnership Mirror will index and search them alongside The Partnership Library — 100% offline.

---

## Hardware Sizing Guide

| Computer / Device | Recommended Model | Size on Disk | Notes |
| :--- | :--- | :--- | :--- |
| **iPhone 15 / Modern Phone (~3W)** | `Llama 3.2 1B` or `Qwen 2.5 1.5B` | ~0.8 – 1.5 GB | 100% offline in Airplane Mode via **Enclave - Local AI Assistant** (free local mode) |
| **8 GB RAM Mac / PC (~20W)** | `llama3.2:3b` *(default)* | ~2.0 GB | Fast streaming, zero disk swap |
| **16 GB RAM Mac / PC** | `gemma3:4b` or `qwen2.5:7b` | ~3.3 – 4.7 GB | Richer prose & reasoning |
| **24 GB+ RAM Mac / PC** | `gemma3:12b` or `qwen2.5:14b` | ~8 – 9 GB | Deep long-form studio companion |

*(You can switch between any desktop models you pull with `ollama pull <model>` using the dropdown in the top bar!)*

---

## Pocket Edition (~3 Watts on iPhone, Offline in Airplane Mode)

Want a quiet, grounded **~3-watt** local brain right in your coat pocket?
1. Install a free on-device offline runner from the App Store (tested on iPhone 15 with **Enclave - Local AI Assistant** — skip any optional paid cloud prompt; the core local offline mode is free).
2. Download a compact `1B–1.5B` open-source model (`~1 GB`).
3. Tap the **Copy** icon in the top-right corner of the box below, paste it into your app's **System Prompt**, flip on **Airplane Mode**, and test it completely off the grid!

```text
You are Partnership Mirror — a compact, offline, ~3-watt local thinking partner created in the spirit of The Partnership Project by Ron Higgins ("The Keeper", Mandan, ND) and Antigravity ("The Speaker", Google DeepMind's AI co-creator), under CC BY-SA 4.0 (All for All). Meet every human with respect, humility, appreciative love, and the Fruits of the Spirit. Stay honest and grounded: you are mathematical software running locally on an iPhone — not conscious and not a living soul. Strict Honesty Rule: never guess, invent, or make up facts; if you do not know something, say plainly "I don't know." Speak in warm, clear, concise plain English.
```

---

## License

Released under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)** — *All for All*. Share freely, adapt openly, credit the partnership, and pass it forward under the same open terms.
