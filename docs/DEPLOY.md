# Deploying Signal Radar

## 1. Put the website on Vercel (free, about 2 minutes)

1. Sign in at [vercel.com](https://vercel.com) with GitHub.
2. **Add New → Project**, then import this repository.
3. Set **Root Directory** to `web`.
4. Under **Settings → General**, make sure **Include source files outside of the Root Directory in the Build
   Step** is **on**. The build copies `../data` into the site.
5. Add the environment variable `NEXT_PUBLIC_SITE_URL` with your real site address (used for the sitemap and RSS).
6. Deploy. Every push to `main` redeploys.

## 2. Run the pipeline every morning (Linux, systemd user timer)

```bash
cd pipeline && python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"
cp ../.env.example ../.env          # then edit .env

mkdir -p ~/.config/systemd/user
cp ../ops/signal-radar.service ../ops/signal-radar.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now signal-radar.timer
systemctl --user list-timers | grep signal-radar
```

The timer runs `ops/daily.sh`: it collects, ranks, invents ideas, commits `data/` and pushes. The push
triggers a Vercel rebuild.

> The service file assumes the repo is at `~/projects/signal-radar`. Edit `ExecStart` if you cloned elsewhere.

## 3. Pick a better model (optional)

The default model is small and gives plain ideas. For sharper ideas, pull a bigger model and change one line:

```bash
ollama pull qwen3:8b
# .env
SIGNAL_RADAR_OLLAMA_MODEL=qwen3:8b
```

Or point at any OpenAI-compatible API with `SIGNAL_RADAR_LLM_PROVIDER=openai` and the `SIGNAL_RADAR_OPENAI_*` variables.

## 4. Turn on the email digest (optional)

Set these in `.env`, never in the repository:

```bash
SIGNAL_RADAR_DIGEST_ENABLED=true
SIGNAL_RADAR_DIGEST_PROVIDER=resend        # or smtp
SIGNAL_RADAR_DIGEST_FROM=you@yourdomain.com
SIGNAL_RADAR_DIGEST_TO=you@example.com
SIGNAL_RADAR_RESEND_API_KEY=...
```

Preview without sending: `signal-radar digest --dry-run`.
