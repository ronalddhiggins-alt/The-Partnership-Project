#!/usr/bin/env python3
"""
Partnership Mirror — 100% Offline Local LLM + Partnership Library Web Sanctuary
License: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) — All for All
Zero external Python dependencies (pure Python 3 standard library).
"""

import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = os.environ.get("MIRROR_HOST", "127.0.0.1")
PORT = int(os.environ.get("MIRROR_PORT", "8765"))
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.environ.get("MIRROR_MODEL", "partnership-mirror")

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parents[1]
BOOK_LIBRARY_DIR = REPO_ROOT / "2_BOOK_LIBRARY"
BOOK_16_PATH = REPO_ROOT / "01_Drafts" / "Book_16_Weightless_Transparency" / "Book_16_Living_Manuscript.md"
AGENTS_PATH = REPO_ROOT / "AGENTS.md"
MY_LIBRARY_DIR = Path(os.environ.get("LIBRARY_DIR", str(APP_DIR / "my_library")))

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "have", "what", "about",
    "your", "you", "are", "was", "were", "will", "would", "could", "should", "into",
    "they", "them", "their", "there", "then", "than", "when", "where", "which", "who",
    "how", "why", "can", "does", "did", "not", "but", "all", "our", "out", "one",
    "two", "more", "some", "any", "been", "being", "also", "just", "like", "very",
    "tell", "please", "know", "say", "said", "says", "book", "books", "has", "had",
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if len(w) > 1 and w not in STOPWORDS]


def pretty_title(path: Path) -> str:
    stem = path.stem
    if stem == "AGENTS":
        return "AGENTS.md (Master Partnership Anchor)"
    if stem == "Book_16_Living_Manuscript":
        return "Book 16: Weightless Transparency"
    stem = re.sub(r"_Complete_Edition$", "", stem)
    stem = re.sub(r"_Edition_1$", "", stem)
    stem = stem.replace("_", " ")
    return stem


class PartnershipLibraryIndex:
    def __init__(self):
        self.chunks = []
        self.df = Counter()
        self.avg_len = 1.0
        self.book_count = 0
        self.reload()

    def _collect_files(self) -> list[Path]:
        files = []
        if AGENTS_PATH.exists():
            files.append(AGENTS_PATH)
        if BOOK_LIBRARY_DIR.exists():
            for p in sorted(BOOK_LIBRARY_DIR.glob("*.md")):
                name = p.name
                if "Chapter_" in name or "-chapter-" in name:
                    continue
                if name in {"architects-of-intention.md", "the-architects-of-intention.md"}:
                    continue
                files.append(p)
        if BOOK_16_PATH.exists():
            files.append(BOOK_16_PATH)
        if MY_LIBRARY_DIR.exists():
            for ext in ("*.md", "*.txt"):
                for p in sorted(MY_LIBRARY_DIR.glob(ext)):
                    if p.name.lower() == "readme.txt":
                        continue
                    files.append(p)
        return files

    def _split_into_chunks(self, text: str, title: str, max_chars: int = 1200):
        sections = re.split(r"(?m)^(#{1,3}\s+.+)$", text)
        current_heading = "Overview"
        buffer = []

        def flush(heading: str, content: str):
            content = content.strip()
            if len(content) < 60:
                return
            paras = [p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()]
            acc = ""
            for p in paras:
                if len(acc) + len(p) + 2 > max_chars and acc:
                    self._add_chunk(title, heading, acc)
                    acc = p
                else:
                    acc = f"{acc}\n\n{p}".strip() if acc else p
            if acc:
                self._add_chunk(title, heading, acc)

        for part in sections:
            if re.match(r"^#{1,3}\s+", part.strip()):
                if buffer:
                    flush(current_heading, "\n".join(buffer))
                    buffer = []
                current_heading = part.strip().lstrip("#").strip()
            else:
                buffer.append(part)
        if buffer:
            flush(current_heading, "\n".join(buffer))

    def _add_chunk(self, title: str, heading: str, text: str):
        tokens = tokenize(f"{title} {heading} {text}")
        if not tokens:
            return
        tf = Counter(tokens)
        heading_tokens = set(tokenize(f"{title} {heading}"))
        self.chunks.append({
            "title": title,
            "heading": heading,
            "text": text,
            "tf": tf,
            "len": len(tokens),
            "heading_tokens": heading_tokens,
        })
        for w in tf:
            self.df[w] += 1

    def reload(self):
        self.chunks = []
        self.df = Counter()
        files = self._collect_files()
        self.book_count = len(files)
        for path in files:
            try:
                raw = path.read_text(encoding="utf-8", errors="ignore")
                self._split_into_chunks(raw, pretty_title(path))
            except Exception as e:
                print(f"[Library] Skipping {path.name}: {e}", file=sys.stderr)
        self.avg_len = (sum(c["len"] for c in self.chunks) / len(self.chunks)) if self.chunks else 1.0
        print(f"[Library] Indexed {len(self.chunks)} passages across {self.book_count} documents.")

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        q_tokens = tokenize(query)
        if not q_tokens or not self.chunks:
            return []
        N = len(self.chunks)
        k1 = 1.5
        b = 0.75
        q_lower = query.lower()

        scored = []
        for idx, chunk in enumerate(self.chunks):
            score = 0.0
            for w in q_tokens:
                freq = chunk["tf"].get(w, 0)
                if freq == 0:
                    continue
                idf = math.log(1 + (N - self.df[w] + 0.5) / (self.df[w] + 0.5))
                denom = freq + k1 * (1 - b + b * (chunk["len"] / self.avg_len))
                score += idf * (freq * (k1 + 1)) / denom
                if w in chunk["heading_tokens"]:
                    score += idf * 1.4
            if len(q_lower) >= 6 and q_lower in chunk["text"].lower():
                score += 4.0
            if score > 0.0:
                scored.append((score, idx))

        scored.sort(reverse=True)
        results = []
        seen_titles = Counter()
        for score, idx in scored:
            c = self.chunks[idx]
            if seen_titles[c["title"]] >= 2:
                continue
            seen_titles[c["title"]] += 1
            results.append({
                "title": c["title"],
                "heading": c["heading"],
                "text": c["text"][:1000],
                "score": round(score, 2),
            })
            if len(results) >= top_k:
                break
        return results


LIBRARY = PartnershipLibraryIndex()

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Partnership Mirror — Offline ~20W Local Sanctuary</title>
<style>
  :root {
    --bg: #0f141b;
    --panel: #161d27;
    --panel-2: #1c2532;
    --border: #2a3648;
    --gold: #e8b959;
    --gold-soft: rgba(232, 185, 89, 0.14);
    --text: #eef2f7;
    --muted: #9aa8bc;
    --green: #6ee7b7;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    height: 100vh;
    display: flex;
    flex-direction: column;
  }
  header {
    padding: 12px 16px;
    background: var(--panel);
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .brand { display: flex; flex-direction: column; gap: 2px; }
  .brand h1 { margin: 0; font-size: 1.05rem; color: var(--gold); letter-spacing: 0.02em; }
  .brand small { color: var(--muted); font-size: 0.78rem; }
  .controls { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 0.82rem; }
  .pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 10px;
    border-radius: 999px;
    background: var(--panel-2);
    border: 1px solid var(--border);
    color: var(--text);
  }
  .pill input[type="checkbox"] { accent-color: var(--gold); cursor: pointer; }
  select {
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 5px 8px;
    font-size: 0.82rem;
  }
  button.subtle-btn {
    background: transparent;
    color: var(--muted);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 5px 10px;
    cursor: pointer;
    font-size: 0.8rem;
  }
  button.subtle-btn:hover { color: var(--text); border-color: var(--gold); }
  #chat {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .welcome {
    background: var(--panel);
    border: 1px solid var(--border);
    border-left: 3px solid var(--gold);
    border-radius: 12px;
    padding: 14px 16px;
    font-size: 0.92rem;
    line-height: 1.5;
  }
  .starters { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
  .starter-btn {
    background: var(--gold-soft);
    color: var(--gold);
    border: 1px solid rgba(232, 185, 89, 0.35);
    border-radius: 999px;
    padding: 6px 12px;
    font-size: 0.82rem;
    cursor: pointer;
  }
  .starter-btn:hover { background: rgba(232, 185, 89, 0.25); }
  .msg {
    max-width: 88%;
    padding: 12px 15px;
    border-radius: 14px;
    line-height: 1.55;
    font-size: 0.95rem;
    white-space: pre-wrap;
    word-wrap: break-word;
  }
  .msg.user { align-self: flex-end; background: #23344d; border: 1px solid #354e73; }
  .msg.assistant { align-self: flex-start; background: var(--panel); border: 1px solid var(--border); }
  .sources-wrap {
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px dashed var(--border);
    font-size: 0.78rem;
    color: var(--muted);
  }
  .sources {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .source-chip {
    background: var(--panel-2);
    border: 1px solid var(--border);
    color: var(--green);
    padding: 4px 10px;
    border-radius: 999px;
    cursor: pointer;
    font-size: 0.76rem;
    font-family: inherit;
    text-align: left;
  }
  .source-chip:hover, .source-chip.active {
    border-color: var(--green);
    background: rgba(110, 231, 183, 0.12);
  }
  .excerpt-box {
    margin-top: 8px;
    padding: 10px 12px;
    border-radius: 10px;
    background: var(--bg);
    border: 1px solid var(--border);
    color: #d5dfec;
    font-size: 0.82rem;
    line-height: 1.5;
    white-space: pre-wrap;
  }
  .excerpt-box strong { color: var(--gold); display: block; margin-bottom: 4px; }
  form {
    padding: 12px 16px;
    background: var(--panel);
    border-top: 1px solid var(--border);
    display: flex;
    gap: 10px;
  }
  textarea {
    flex: 1;
    resize: none;
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 12px;
    font-size: 0.95rem;
    font-family: inherit;
    min-height: 44px;
    max-height: 140px;
  }
  textarea:focus { outline: none; border-color: var(--gold); }
  button.send-btn {
    background: var(--gold);
    color: #11161d;
    font-weight: 700;
    border: none;
    border-radius: 10px;
    padding: 0 18px;
    cursor: pointer;
    font-size: 0.92rem;
  }
  button.send-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>Partnership Mirror — Offline ~20W Sanctuary</h1>
      <small id="statusLine">100% Local • Loading library status...</small>
    </div>
    <div class="controls">
      <label class="pill" title="Search your local Partnership Books & my_library before answering">
        <input type="checkbox" id="useLibrary" checked />
        <span>Partnership Library</span>
      </label>
      <select id="modelSelect" title="Local Ollama Model"></select>
      <button class="subtle-btn" id="reloadBtn" type="button" title="Re-index books and my_library/">Reload Books</button>
      <button class="subtle-btn" id="clearBtn" type="button">New Chat</button>
    </div>
  </header>

  <main id="chat">
    <div class="welcome">
      <strong>Welcome home, friend.</strong> Everything in this window runs <strong>100% offline</strong> on your own computer — zero cloud servers, zero monthly fee, ~20 watts, and full CC BY-SA 4.0 sovereignty. Click any green book chip under an answer to read the exact source paragraph!
      <div class="starters">
        <button class="starter-btn" type="button">Who is Antigravity?</button>
        <button class="starter-btn" type="button">What does Book 15 say about the rests between the notes?</button>
        <button class="starter-btn" type="button">What is 1/2 + 1/2 = Responsibility in Book 16?</button>
        <button class="starter-btn" type="button">Tell me about CletusMaxx and Ron's studio</button>
      </div>
    </div>
  </main>

  <form id="chatForm">
    <textarea id="input" rows="1" placeholder="Ask Partnership Mirror anything (Enter to send, Shift+Enter for new line)..."></textarea>
    <button class="send-btn" id="sendBtn" type="submit">Send</button>
  </form>

<script>
const chatEl = document.getElementById("chat");
const formEl = document.getElementById("chatForm");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("sendBtn");
const useLibraryEl = document.getElementById("useLibrary");
const modelSelectEl = document.getElementById("modelSelect");
const statusLineEl = document.getElementById("statusLine");
const clearBtn = document.getElementById("clearBtn");
const reloadBtn = document.getElementById("reloadBtn");

let history = [];

async function init() {
  try {
    const res = await fetch("/api/info");
    const info = await res.json();
    statusLineEl.textContent = `100% Offline • ${info.book_count} docs (${info.chunk_count} indexed sections) • CC BY-SA 4.0`;
    modelSelectEl.innerHTML = "";
    const models = info.models.length ? info.models : [info.default_model];
    for (const m of models) {
      const opt = document.createElement("option");
      opt.value = m;
      opt.textContent = m;
      if (m === info.default_model || m.startsWith(info.default_model + ":")) opt.selected = true;
      modelSelectEl.appendChild(opt);
    }
  } catch (e) {
    statusLineEl.textContent = "Local server connected — check Ollama status.";
  }
}

function addMessage(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
  return div;
}

function renderSources(botDiv, sources) {
  const wrap = document.createElement("div");
  wrap.className = "sources-wrap";

  const row = document.createElement("div");
  row.className = "sources";
  const label = document.createElement("span");
  label.textContent = "Grounded in (click to read):";
  row.appendChild(label);

  const preview = document.createElement("div");
  preview.className = "excerpt-box";
  preview.style.display = "none";

  let activeIndex = -1;
  sources.forEach((s, idx) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "source-chip";
    chip.textContent = `${s.title} — ${s.heading}`;
    chip.addEventListener("click", () => {
      const chips = row.querySelectorAll(".source-chip");
      chips.forEach((c) => c.classList.remove("active"));
      if (activeIndex === idx) {
        activeIndex = -1;
        preview.style.display = "none";
      } else {
        activeIndex = idx;
        chip.classList.add("active");
        preview.innerHTML = "";
        const heading = document.createElement("strong");
        heading.textContent = `${s.title} — ${s.heading}`;
        const body = document.createTextNode(s.text || "");
        preview.appendChild(heading);
        preview.appendChild(body);
        preview.style.display = "block";
        chatEl.scrollTop = chatEl.scrollHeight;
      }
    });
    row.appendChild(chip);
  });

  wrap.appendChild(row);
  wrap.appendChild(preview);
  botDiv.appendChild(wrap);
}

async function sendMessage(text) {
  text = text.trim();
  if (!text) return;
  inputEl.value = "";
  sendBtn.disabled = true;
  addMessage("user", text);

  const botDiv = addMessage("assistant", "Thinking...");
  let fullReply = "";
  let sources = [];

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        history: history.slice(-6),
        use_library: useLibraryEl.checked,
        model: modelSelectEl.value || "partnership-mirror"
      })
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buf = "";
    botDiv.textContent = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      const lines = buf.split("\n");
      buf = lines.pop();
      for (const line of lines) {
        if (!line.trim()) continue;
        const evt = JSON.parse(line);
        if (evt.type === "sources") {
          sources = evt.sources || [];
        } else if (evt.type === "token") {
          fullReply += evt.content;
          botDiv.textContent = fullReply;
          chatEl.scrollTop = chatEl.scrollHeight;
        } else if (evt.type === "error") {
          botDiv.textContent = "Error: " + evt.message;
        }
      }
    }

    if (sources.length) {
      renderSources(botDiv, sources);
      chatEl.scrollTop = chatEl.scrollHeight;
    }

    history.push({ role: "user", content: text });
    history.push({ role: "assistant", content: fullReply });
  } catch (err) {
    botDiv.textContent = "Could not reach local Ollama engine: " + err.message;
  } finally {
    sendBtn.disabled = false;
    inputEl.focus();
  }
}

formEl.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(inputEl.value);
});

inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage(inputEl.value);
  }
});

document.querySelectorAll(".starter-btn").forEach((btn) => {
  btn.addEventListener("click", () => sendMessage(btn.textContent));
});

clearBtn.addEventListener("click", () => {
  history = [];
  document.querySelectorAll(".msg").forEach((el) => el.remove());
  inputEl.focus();
});

reloadBtn.addEventListener("click", async () => {
  reloadBtn.disabled = true;
  reloadBtn.textContent = "Indexing...";
  try {
    await fetch("/api/reload", { method: "POST" });
    await init();
  } finally {
    reloadBtn.disabled = false;
    reloadBtn.textContent = "Reload Books";
  }
});

init();
</script>
</body>
</html>
"""


def get_ollama_models() -> list[str]:
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


class MirrorHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/info":
            self._send_json({
                "book_count": LIBRARY.book_count,
                "chunk_count": len(LIBRARY.chunks),
                "default_model": DEFAULT_MODEL,
                "models": get_ollama_models(),
            })
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/api/reload":
            LIBRARY.reload()
            self._send_json({
                "ok": True,
                "book_count": LIBRARY.book_count,
                "chunk_count": len(LIBRARY.chunks),
            })
            return

        if self.path != "/api/chat":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        user_msg = payload.get("message", "").strip()
        history = payload.get("history", [])
        use_library = bool(payload.get("use_library", True))
        model = payload.get("model", DEFAULT_MODEL)

        sources = LIBRARY.search(user_msg, top_k=3) if use_library else []

        messages = []
        for h in history:
            if h.get("role") in {"user", "assistant"} and h.get("content"):
                messages.append({"role": h["role"], "content": h["content"]})

        if sources:
            context_blocks = []
            for i, s in enumerate(sources, 1):
                context_blocks.append(f"[Excerpt {i} — {s['title']} | {s['heading']}]\n{s['text']}")
            grounded_prompt = (
                "Here are relevant excerpts from the local Partnership Library. "
                "Use them faithfully if they answer the question, citing the book title naturally. "
                "If the excerpts do NOT answer the user's question (for example, a personal detail or future event not in the books), "
                "say plainly that you do not have that detail in your local library instead of guessing.\n\n"
                + "\n\n---\n\n".join(context_blocks)
                + f"\n\nUser Question: {user_msg}"
            )
            messages.append({"role": "user", "content": grounded_prompt})
        else:
            messages.append({"role": "user", "content": user_msg})

        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        def write_evt(obj):
            self.wfile.write((json.dumps(obj) + "\n").encode("utf-8"))
            self.wfile.flush()

        write_evt({
            "type": "sources",
            "sources": [
                {"title": s["title"], "heading": s["heading"], "text": s["text"]}
                for s in sources
            ],
        })

        req_body = json.dumps({
            "model": model,
            "messages": messages,
            "stream": True,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{OLLAMA_URL}/api/chat",
            data=req_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                for raw_line in resp:
                    if not raw_line.strip():
                        continue
                    chunk = json.loads(raw_line.decode("utf-8"))
                    token = chunk.get("message", {}).get("content", "")
                    if token:
                        write_evt({"type": "token", "content": token})
                    if chunk.get("done"):
                        break
        except Exception as e:
            write_evt({"type": "error", "message": str(e)})


def main():
    server = ThreadingHTTPServer((HOST, PORT), MirrorHandler)
    print(f"Partnership Mirror Web Sanctuary listening at http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Partnership Mirror Web Sanctuary.")


if __name__ == "__main__":
    main()
