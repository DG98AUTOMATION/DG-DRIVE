# DG DRIVE — Phase 1 acceptance

## Included
- [x] Independent repository scaffold
- [x] Docker Compose topology
- [x] PostgreSQL persistent volume and health check
- [x] MinIO private object-storage service and persistent volume
- [x] FastAPI health endpoint
- [x] Responsive React web shell
- [x] Caddy reverse-proxy template
- [x] Environment template and secret exclusions

## Later phases
- [ ] Authentication and password reset
- [ ] Admin/member role enforcement
- [ ] Folder/file CRUD and object upload/download
- [ ] Quotas, sharing, audit history and trash recovery
- [ ] PWA and Android package
- [ ] Automated backup and restore

Before public deployment: replace sample secrets, configure a real domain and HTTPS, firewall the host, verify volumes, and test off-host backup/restore. The UI is a scaffold; upload controls are intentionally disabled.
