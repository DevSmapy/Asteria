# Contributing

## Branching

- Long-lived: `main` only
- Features: `feat/mvp-NN-short-name` or `chore/...`
- Fixes: `fix/mvp-NN-...`

See [roadmap](../product/roadmap.md).

## PR requirements

1. `docker compose run --rm test` passes
2. Update the relevant `docs/phases/NN-*.md`
3. Keep README short — put details under `docs/`

## Commit style

Imperative subject, focus on why. Example:

```text
Add EventBus and Docker-first bootstrap scaffold
```
