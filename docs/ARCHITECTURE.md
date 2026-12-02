# Architecture

Signal Radar is two programs that talk through plain JSON files.

```mermaid
flowchart TD
    subgraph pipeline["🐍 pipeline/ (Python, runs on your computer)"]
        S["sources.yaml"] --> F["fetchers: rss · hn · spaceflight · github"]
        F --> N["normalise + dedupe"]
        N --> R["rank + tag 🔥"]
        R --> I["idea engine<br/>(Ollama or any OpenAI-compatible API)"]
        I --> W["write JSON"]
    end
    W --> D[("data/<br/>latest.json · YYYY-MM-DD.json<br/>index.json · sources.json")]
    D --> WEB["🌐 web/ (Next.js, static)"]
    D --> DG["📧 digest (optional)"]
    WEB --> V["Vercel"]
```

## Why it is built this way

| Choice | Reason |
|---|---|
| JSON files, no database | Simple, free, versioned in git, nothing to host or secure |
| Static site | Fast, cheap, safe: pages are built ahead of time |
| Pipeline runs locally | The default model (Ollama) lives on the owner's computer; cloud runners cannot reach it |
| Sources in a YAML file | Adding a source is a one-entry change, no code |
| One fetcher per source *type* | One RSS function serves dozens of feeds |
| Validate every model reply | Language models are unreliable; bad output is dropped, never published |
| Template fallback | A bad day for the model must not mean an empty site |
| Tracking in `localStorage` | No accounts, no server, no personal data |

## Failure behaviour

- A failing source is recorded in the run report and skipped. The run continues.
- A failing model call triggers a retry, then template ideas.
- A missing data folder makes the site show friendly empty states, not errors.

## Data files

| File | Contents |
|---|---|
| `data/latest.json` | Today's report: ranked items, ideas, per-source health |
| `data/YYYY-MM-DD.json` | The same report, kept for the archive |
| `data/index.json` | Available dates, newest first |
| `data/sources.json` | The source list, shown on the Sources page |
| `data/shipped.json` | Optional curated log of shipped projects: `{"shipped": [{"title", "url", "note"}]}` |

## Daily operation

`ops/daily.sh` runs the pipeline, commits `data/` and pushes. Vercel rebuilds on every push. A systemd user timer
(`ops/signal-radar.timer`) runs it each morning. See [DEPLOY.md](DEPLOY.md).
