# docker-compose-webapp

Production-ready **multi-container application stack** using Docker Compose.

Includes a Python (Flask) backend, PostgreSQL database, Redis cache, and Nginx reverse proxy — all wired together and ready to deploy on any VPS in minutes.

---

## Architecture

```
                        ┌─────────────────────────────────────┐
                        │           Docker Network             │
Internet ──► Nginx :80  │  ┌─────────┐     ┌──────────────┐  │
             (reverse   │  │  Flask  │────►│  PostgreSQL  │  │
              proxy)    │  │  app    │     │  :5432       │  │
                        │  │  :5000  │────►│              │  │
                        │  └─────────┘     └──────────────┘  │
                        │       │                             │
                        │       ▼                             │
                        │  ┌─────────┐                        │
                        │  │  Redis  │                        │
                        │  │  :6379  │                        │
                        │  └─────────┘                        │
                        └─────────────────────────────────────┘
```

| Service    | Image               | Port (internal) | Purpose              |
|------------|---------------------|-----------------|----------------------|
| nginx      | nginx:alpine        | 80              | Reverse proxy / SSL  |
| app        | custom (Dockerfile) | 5000            | Flask REST API       |
| db         | postgres:15-alpine  | 5432            | Primary database     |
| redis      | redis:7-alpine      | 6379            | Caching / sessions   |

---

## Project Structure

```
docker-compose-webapp/
├── app/
│   ├── Dockerfile          # Multi-stage Python image
│   ├── requirements.txt    # Python dependencies
│   ├── main.py             # Flask application
│   └── config.py           # App configuration (reads from env)
├── nginx/
│   ├── nginx.conf          # Main Nginx config
│   └── conf.d/
│       └── app.conf        # Reverse proxy config for the app
├── docker-compose.yml          # Development compose file
├── docker-compose.prod.yml     # Production overrides (restart, logging, etc.)
├── .env.example                # Environment variable template
├── .gitignore
└── README.md
```

---

## Quick Start

**1. Clone**
```bash
git clone https://github.com/YOUR_USERNAME/docker-compose-webapp.git
cd docker-compose-webapp
```

**2. Configure environment**
```bash
cp .env.example .env
nano .env  # Set your secrets
```

**3. Build and start (development)**
```bash
docker compose up --build
```

**4. Open in browser**
```
http://localhost
```

**5. Run in production (with restart policies and log limits)**
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

---

## Environment Variables (`.env`)

| Variable | Example | Description |
|----------|---------|-------------|
| `POSTGRES_DB` | `app_db` | Database name |
| `POSTGRES_USER` | `app_user` | Database user |
| `POSTGRES_PASSWORD` | `secret` | Database password |
| `REDIS_PASSWORD` | `secret` | Redis auth password |
| `SECRET_KEY` | `change-me-...` | Flask secret key |
| `FLASK_ENV` | `production` | Flask environment |
| `APP_PORT` | `5000` | Internal app port |

---

## Useful Commands

```bash
# View running containers
docker compose ps

# View app logs
docker compose logs -f app

# Run a command inside the app container
docker compose exec app bash

# Connect to PostgreSQL
docker compose exec db psql -U app_user -d app_db

# Connect to Redis
docker compose exec redis redis-cli -a $REDIS_PASSWORD

# Stop all containers
docker compose down

# Stop and remove volumes (WARNING: deletes database data)
docker compose down -v

# Rebuild a single service
docker compose up -d --build app
```

---

## Health Checks

All services include Docker health checks:

- **app**: `GET /health` returns `{"status": "ok"}`
- **db**: `pg_isready` every 10 seconds
- **redis**: `redis-cli ping` every 10 seconds
- **nginx**: starts only after `app` is healthy

---

## Production Checklist

- [ ] Set strong passwords in `.env` (never use defaults)
- [ ] Enable HTTPS — add Certbot / Let's Encrypt (see `nginx/conf.d/app.conf`)
- [ ] Set `FLASK_ENV=production` in `.env`
- [ ] Use `docker-compose.prod.yml` for restart policies
- [ ] Configure log rotation in `docker-compose.prod.yml`
- [ ] Mount PostgreSQL data to a named volume (already done)
- [ ] Set up regular database backups

---

## License

MIT
