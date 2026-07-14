# Getting started

Asteria’s supported development path is **Docker Compose**. You do not need a
local Python install to contribute.

## Prerequisites

- Docker Engine or Docker Desktop
- Git

## Clone & verify

```bash
git clone <repo-url> Asteria
cd Asteria
docker compose run --rm test
```

That builds `docker/Dockerfile.dev`, syncs dependencies with `uv`, runs `ruff`,
and runs `pytest`.

## Interactive shell

```bash
docker compose run --rm dev
# inside the container:
asteria info
asteria run --config config/test.yaml
```

## Host Python (optional)

If you already use `uv` on the host:

```bash
uv sync --all-extras --group dev
uv run pytest -q
```

Docker remains the path documented for onboarding and CI.

Next: [Docker details](docker.md) · [Phase 00](../phases/00-bootstrap.md)
