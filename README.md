# Neural Link Terminal

A retro-futuristic chat terminal powered by an n8n webhook backend.

## Live

**https://claude-code-test-jade-omega.vercel.app**

## Local Development

1. Create a `.env` file (see `.env.example`):
   ```
   N8N_WEBHOOK_URL=https://your-n8n-instance.app.n8n.cloud/webhook/your-webhook-id
   ```

2. Start the local server:
   ```
   python3 server.py
   ```

3. Open http://localhost:8000

## Deployment

Deployed on Vercel with automatic deploys on push to `main`. The `N8N_WEBHOOK_URL` environment variable is configured as an encrypted secret in Vercel.

## Architecture

- **`index.html`** — Frontend terminal UI with matrix rain effect
- **`server.py`** — Local Python dev server that proxies `/chat` requests to n8n
- **`api/chat.py`** — Vercel serverless function (same proxy for production)
- **`vercel.json`** — Rewrites `/chat` → `/api/chat`
