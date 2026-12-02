# Contributing to Signal Radar 📡

Thanks for helping. The easiest first contributions are a **new source**, a **better prompt**
or a **bug report**.

## Ground rules

- Be kind. Read the [Code of Conduct](CODE_OF_CONDUCT.md).
- Never commit secrets, personal data or anything you do not have the right to share.
- Keep changes small and focused. One idea per pull request.
- Every fetcher must respect the source's terms, set a clear user agent and cache its results.

## Adding a source

1. Add one entry to `pipeline/sources.yaml` with a name, topic, type, URL and a note on the source's terms.
2. Run `signal-radar check-sources` and make sure it answers.
3. Open a pull request. Say which topic it belongs to and why it is useful.

## Development setup

```bash
# pipeline
cd pipeline && python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]" && pytest

# website
cd web && npm install && npm run dev
```

Run `ruff check .` and `ruff format .` in `pipeline/` before you push. New code needs a test, and tests must
not use the network: save a sample feed and parse that.

## Pull request checklist

- [ ] Tests pass, and new behaviour has a test
- [ ] No secrets or personal data in the diff
- [ ] Documentation updated if behaviour changed
