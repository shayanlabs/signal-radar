# Security Policy

## Reporting a vulnerability

Please **do not** open a public issue for a security problem. Use GitHub's
**Security → Report a vulnerability** form on this repository so it stays private until it is fixed.

Include what you found, how to reproduce it, and what it could allow.

## What counts

- Secrets or personal data leaking into the repo, the data files or the website
- Ways to make the pipeline fetch or send somewhere it should not
- Injection through feed content into the website or the digest email

## Secrets

API keys and SMTP logins belong in a local `.env` or in repository secrets. If you ever see a real
secret in this repository, report it and treat it as compromised.
