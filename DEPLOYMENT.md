# DigitalOcean Docker and Traefik Deployment

This application is a single FastAPI process that serves the portfolio and RAG API.

## 1. Server requirements

- A DigitalOcean Ubuntu server
- Docker and Docker Compose
- A DNS A record for a hostname
- An existing Traefik container attached to an external Docker network named `traefik`
- Port 80 and 443 open in the server firewall

Example Traefik network setup:

```bash
docker network create traefik
```

Your Traefik service must provide the `websecure` entrypoint and a TLS certificate resolver named `letsencrypt`. This document does not configure Traefik itself.

## 2. Copy the project

```bash
git clone <your-repository-url>
cd IS373-review2
```

Edit `docker-compose.yml` and replace `scheduling.example.com` with the real DNS hostname.

## 3. Configure secrets

Create `/etc/profile.d`-style shell environment values or an environment file only on the server. Never commit them.

```bash
export OPENAI_API_KEY='your-server-only-key'
export OPENAI_MODEL='gpt-4o-mini'
```

If Docker Compose is started in the same shell, it receives both variables. An alternative is to create a protected `.env` file on the server:

```bash
printf 'OPENAI_API_KEY=%s\nOPENAI_MODEL=gpt-4o-mini\n' 'your-server-only-key' > .env
chmod 600 .env
docker compose up -d --build
```

Do not publish a paid API key in the browser or source repository.

## 4. Build and start

```bash
docker compose up -d --build
docker compose ps
docker compose logs --tail=100 app
```

The Compose service stores SQLite data in the `scheduling-data` named volume. SQLite is suitable for this small prototype; a larger or multi-instance deployment should move to a relational database service.

## 5. Verify

Open:

```text
https://your-hostname/
https://your-hostname/api/health
https://your-hostname/api/sources
```

Use the portfolio UI to submit a scheduling question. Confirm whether the response is labeled:

- `AI-generated answer`
- `Extractive fallback answer`
- `No-evidence response`

The Docker health check verifies only that the FastAPI health endpoint responds. It does not verify OpenAI credentials or external network access.

## 6. Logs, updates, and rollback

View logs:

```bash
docker compose logs -f app
```

Deploy an update:

```bash
git pull
docker compose up -d --build
docker compose ps
```

Before major source or data changes, back up the Docker volume:

```bash
docker run --rm \
  -v scheduling-data:/data \
  -v "$PWD:/backup" \
  alpine tar czf /backup/scheduling-data.tgz -C /data .
```

Keep a record of the deployed commit and run automated tests before each deployment.
