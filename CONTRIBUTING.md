# Contributing to Signal Radar 📡

Thanks for helping. The easiest first contributions are a **new source**, a **better prompt**
or a **bug report**.

## Ground rules

- Be kind. Read the [Code of Conduct](CODE_OF_CONDUCT.md).
- Never commit secrets, personal data or anything you do not have the right to share.
- Keep changes small and focused. One idea per pull request.
- Every fetcher must respect the source's terms, set a clear user agent and cache its results.

## Adding a source (planned workflow)

1. Add one entry to `pipeline/sources.yaml` with a name, topic, type, URL and a note on the source's terms.
2. Run `check-sources` and make sure it answers.
3. Open a pull request. Say which topic it belongs to and why it is useful.

## Development setup (planned)

```bash
# pipeline
cd pipeline && python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]" && pytest

# website
cd web && npm install && npm run dev
```

The commands above arrive with the first pipeline and web commits. Until then, open an issue to
discuss what you would like to build.

## Pull request checklist

- [ ] Tests pass, and new behaviour has a test
- [ ] No secrets or personal data in the diff
- [ ] Documentation updated if behaviour changed
