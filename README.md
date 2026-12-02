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
> 🚧 **Early development.** This repository was just created. Everything marked ✅ exists today,
> everything marked ⬜ is planned. The README never promises more than the code does.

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

Signal Radar aims for **50+ sources across six topics**. A source only goes live after the
`check-sources` command confirms it answers and its terms allow this use.

| Topic | Examples (planned, not yet verified) |
|---|---|
| 🤖 AI and ML | arXiv cs.LG and cs.AI, Hugging Face blog, Hacker News |
| 🔬 Tiny and edge AI | Hackster, Hackaday, ESP32 and embedded communities |
| 🚀 Space | Spaceflight News, NASA feeds |
| 💻 Tech | Hacker News, Lobsters, The Register |
| 🌍 World | Google News RSS, Wikipedia Current Events, GDELT |
| 🛠️ Builders | GitHub search for fast-rising repositories |

## 🤖 The idea engine

**Local first.** By default the engine talks to a model running on your own machine through
[Ollama](https://ollama.com), so nothing leaves your computer. A single config switch points it at any
OpenAI-compatible API when you want sharper ideas.

## 🧱 Tech stack

| Layer | Choice |
|---|---|
| Pipeline | Python 3.12 · feedparser · httpx · pydantic · pytest · ruff |
| Website | Next.js (App Router) · TypeScript · Tailwind CSS |
| Data | Plain JSON files in `data/`, versioned in git |
| Hosting | Vercel (free tier) |
| CI | GitHub Actions |

## 🗺️ Roadmap

- [x] ✅ Repository, licence, community files
- [ ] ⬜ Pipeline: sources file, fetchers, dedupe, ranking, `check-sources`
- [ ] ⬜ Idea engine: Ollama provider, schema validation, retries
- [ ] ⬜ Website: today's ideas, archive, news filters, idea pages
- [ ] ⬜ Save and track ideas in the browser
- [ ] ⬜ Daily email digest (off by default)
- [ ] ⬜ CI, Dependabot, a daily scheduled run
- [ ] ⬜ A public "shipped" log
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
