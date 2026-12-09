# DG DRIVE
Private self-hosted cloud storage for DG Automation.

## Phase 1 scaffold
- Responsive React + TypeScript web shell
- FastAPI health/API baseline
- PostgreSQL metadata database
- MinIO S3-compatible private object storage
- Docker Compose and Caddy reverse-proxy template

Authentication, roles, file CRUD, upload/download, sharing, quotas, backup automation and Android packaging are later phases.

## Local deployment
1. Copy `.env.example` to `.env`.
2. Replace every sample password with long random secrets.
3. Run `docker compose up -d --build`.
4. Open http://localhost:8080
5. Check http://localhost:8000/health

The API port and web port bind to localhost by default. For internet deployment, configure DNS and Caddy, firewall the host, and use HTTPS. Do not expose PostgreSQL or MinIO directly.

## Data persistence
PostgreSQL and MinIO use separate persistent Docker volumes. Back up both; a database dump does not include file objects.

## Security
Never commit `.env`. Keep MinIO credentials server-side. Restrict firewall access. Configure off-host backups and test restore before production.
