# Design

## Context

See proposal.md. The Compose file starts four services on one host: PostGIS (`db`), the Django/gunicorn web process, Redis 7, and a Celery worker with beat. The Dockerfile builds a Python 3.12 image with GDAL/PROJ. Render production notes size the web service at 1 CPU / 2 GB and the database at 1 GB; those are separate Render plans, not a published VPS minimum.

## Goals / Non-Goals

**Goals:**
- Put a short, English requirements section where the README Docker install is read.
- Ground every figure in repository evidence, and mark conservative recommendations as such.

**Non-Goals:**
- A full VPS install guide (TLS, reverse proxy, backups, S3).
- Changing Compose, Render plans, or measuring a live VPS.
- Translating the README.

## Decisions

1. **Place the section in the README Docker install.** The help FAQ already sends self-hosters to that README. A separate guide would be easier to miss.

2. **CPU: 2 vCPU (conservative recommendation).** Production web is documented as 1 CPU (`render.yaml`: "Standard = 1 CPU / 2 GB"). Compose also runs PostGIS, Redis, and Celery on the same host. The repository does not publish a VPS CPU minimum, so 2 vCPU is a conservative recommendation covering the documented web CPU plus the other Compose services.

3. **RAM: 8 GB (conservative recommendation).** Production web is at least 2 GB and the production database at least 1 GB (`openspec/specs/render-deployment/spec.md`). On Render those are separate instances. A VPS runs web, database, Redis, Celery, Docker, and the OS together. 4 GB would only cover the two documented production memory sizes. 8 GB is the conservative recommendation; it is not a measured VPS figure. Starter (512 MB) was exceeded on the web service in production.

4. **Disk: 20 GB free (conservative recommendation).** Compose keeps named volumes `postgres-data` and `dbbackups`. With `USE_S3` unset, uploads stay on local disk. The repository publishes no disk minimum and this change did not measure image size, so 20 GB is a conservative starting recommendation plus room for uploads and database growth.

5. **Software: Git, Docker Engine, Docker Compose.** The README install is `git clone`, `cp .env.example .env`, `docker compose up --build`. Python, PostGIS, Redis, and GDAL come from the images.

## Risks / Trade-offs

- [A reader treats 8 GB / 2 vCPU / 20 GB as measured minima] → The README states they are recommendations drawn from the repository, not VPS benchmarks.
- [A busy install needs more than the recommendation] → The section says uploads and database growth need extra disk; it does not claim a capacity ceiling.

## Open Questions

- The owner may replace the conservative CPU, RAM, or disk figures after a measured self-host run.
