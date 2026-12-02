<div align="center">

# 📡 Signal Radar

**The world's tech news goes in. Project ideas worth building come out.**

Signal Radar reads AI, tiny-AI, space and tech news from dozens of sources, then turns it into
**5 buildable GitHub project ideas every day**, from weekend hacks to
_"run a language model on an $8 chip"_ madness.

[![Status](https://img.shields.io/badge/status-early%20development-orange?style=for-the-badge)](#-roadmap)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](pipeline)
[![Next.js](https://img.shields.io/badge/next.js-web-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](web)
[![Local first](https://img.shields.io/badge/AI-local%20first-8A2BE2?style=for-the-badge)](#-the-idea-engine)

[**How it works**](#-how-it-works) ·
[**What an idea looks like**](#-what-an-idea-looks-like) ·
[**Sources**](#%EF%B8%8F-sources) ·
[**Roadmap**](#-roadmap) ·
[**Contributing**](#-contributing)

</div>

---

> [!NOTE]
> 🚧 **v0.1: working, still young.** Everything marked ✅ exists and is tested today, everything marked ⬜ is
> planned. The README never promises more than the code does. Idea quality depends on the model you run:
> the default is small and local, so ideas are plain until you point it at a bigger one
> ([how](docs/DEPLOY.md#3-pick-a-better-model-optional)).

<div align="center">

![Signal Radar home page](docs/images/home.jpg)

</div>

## ✨ Why this exists

Everyone is building something with AI right now: models squeezed onto microcontrollers,
agents that guard secrets, tools nobody asked for and everybody wants. The hard part is not
_how_ to build. It is **knowing what is worth building next**.

Signal Radar watches the signal, ignores the noise, and hands you a short list of ideas, each with
a first step you can finish in under an hour.

| 🧠 You get | 📌 Instead of |
|---|---|
| 5 ideas a day, each with a first step | 200 open tabs |
| A link from every idea to the news that inspired it | "I read something about that once" |
| A 🔥 tag for extreme tiny-AI and edge projects | Missing the wild stuff |
| A public log of ideas people actually shipped | Ideas that die in a notes app |

## 🧭 How it works

```mermaid
flowchart LR
    A["📰 50+ sources<br/>RSS · APIs"] --> B["🧹 Normalise<br/>and dedupe"]
    B --> C["📊 Rank by topic<br/>and heat"]
    C --> D["🤖 Idea engine<br/>local LLM"]
    D --> E["🗂️ data/*.json"]
    E --> F["🌐 Next.js site"]
    E --> G["📧 Daily digest"]
```

1. **Collect.** A Python pipeline fetches every enabled source politely (caching, timeouts, a clear user agent).
2. **Clean.** Titles and links are normalised, duplicates are merged.
3. **Rank.** Items are scored by topic and by how fast they are rising.
4. **Invent.** An LLM turns the top items into project ideas and a strict JSON schema checks every reply.
5. **Publish.** The results are written to `data/`, the website rebuilds, and an optional email digest goes out.

## 🔥 What an idea looks like

> [!NOTE]
> This is an **example of the planned format**, not live output.

```json
{
  "title": "Pocket quiz bot on an ESP32-S3",
  "pitch": "A tiny quantized language model that answers flash-card questions with no internet.",
  "difficulty": 4,
  "stack": ["C++", "Python", "quantization"],
  "first_step": "Run a 15M-parameter model on your PC and measure its size and speed.",
  "hardware": "ESP32-S3",
  "tags": ["🔥 tiny-ai", "edge"],
  "why_hot": ["link to the news item that inspired it"]
}
```

## 🗂️ Sources

**57 sources across six topics** (checked on 3 Dec 2026: 55 answered in the first full run). A source goes live
only after `signal-radar check-sources` confirms it answers. See [`pipeline/sources.yaml`](pipeline/sources.yaml).

| Topic | Examples |
|---|---|
| 🤖 AI and ML | arXiv (cs.LG, cs.AI, cs.CL, cs.CV, cs.RO), Hugging Face, OpenAI, Google DeepMind, MIT News, Simon Willison |
| 🔬 Tiny and edge AI | Hackaday, Arduino, Raspberry Pi, Adafruit, CNX Software, Espressif, GitHub TinyML and ESP32 repos |
| 🚀 Space | NASA, Spaceflight News API, Space.com, Universe Today |
| 💻 Tech | Hacker News (official API), Lobsters, The Register, Ars Technica, IEEE Spectrum, Wired |
| 🌍 World | Google News (tech, science, world), BBC, NPR, The Guardian |
| 🛠️ Builders | GitHub fast-rising LLM repos, Product Hunt, dev.to |

Source terms vary. Headlines and links only: Signal Radar never copies full articles.

## 🚀 Quickstart

```bash
git clone https://github.com/shayanlabs/signal-radar && cd signal-radar

# 1. the pipeline (Python 3.12+)
cd pipeline
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q                         # 45 tests, no network needed
signal-radar check-sources        # which feeds answer right now
signal-radar run                  # fetch, rank, invent ideas into ../data
signal-radar digest --dry-run     # preview the email digest

# 2. the website (Node 22+)
cd ../web
npm install
npm run dev                       # http://localhost:3000
```

The default idea engine expects [Ollama](https://ollama.com) with a model such as `qwen3:1.7b`.
Without it, `signal-radar run --no-llm` still works using template ideas.

## 🗂️ Project layout

```
pipeline/   Python package: sources.yaml, fetchers, dedupe, rank, ideas, digest, CLI, tests
web/        Next.js site that reads the JSON in data/
data/       The pipeline's output, committed so the site can build from it
ops/        Daily run script and systemd timer
docs/       Architecture, deployment and a read-along learning guide
```

## 📚 Docs

- [Architecture](docs/ARCHITECTURE.md): how the pieces fit and why
- [Deploying](docs/DEPLOY.md): Vercel, the daily timer, bigger models, the email digest
- [Learn the code](docs/learn/README.md): a plain-words guide with questions, for beginners

## 🤖 The idea engine

**Local first.** By default the engine talks to a model running on your own machine through
[Ollama](https://ollama.com), so nothing leaves your computer. A single config switch points it at any
OpenAI-compatible API when you want sharper ideas.

## 🧱 Tech stack

| Layer | Choice |
|---|---|
| Pipeline | Python 3.12 · feedparser · httpx · pydantic · pytest · ruff |
| Website | Next.js (App Router) · TypeScript · hand-written CSS (no UI framework) |
| Data | Plain JSON files in `data/`, versioned in git |
| Hosting | Vercel (free tier) |
| CI | GitHub Actions |

## 🗺️ Roadmap

- [x] ✅ Repository, licence, community files
- [x] ✅ Pipeline: 57 sources, fetchers, dedupe, ranking, `check-sources` (45 tests)
- [x] ✅ Idea engine: Ollama and OpenAI-compatible providers, schema validation, retries, fallback
- [x] ✅ Website: today's ideas, archive with filters, news with search, idea pages, sources, RSS
- [x] ✅ Save and track ideas in the browser
- [x] ✅ Daily email digest (built, off by default)
- [x] ✅ CI, Dependabot, daily timer script
- [ ] ⬜ Live deployment on Vercel (needs the owner's login: see [DEPLOY.md](docs/DEPLOY.md))
- [ ] ⬜ Sharper ideas with a larger default model and a tuned prompt
- [ ] ⬜ A public "shipped" log, curated in `data/shipped.json`
- [ ] ⬜ Community: ideas submitted by visitors

## 🤝 Contributing

New sources, better prompts, bug reports and wild ideas are all welcome. Start with
[CONTRIBUTING.md](CONTRIBUTING.md). Adding a source is meant to be a one-entry change.

## 🛡️ Privacy and etiquette

- Signal Radar collects **no analytics and no personal data**.
- Secrets (API keys, SMTP logins) live in a local `.env` or in repository secrets. They are never committed.
- Every request identifies itself, respects each source's terms, and is cached to avoid hammering anyone.

## 📜 License

[MIT](LICENSE). Build something great with it.
