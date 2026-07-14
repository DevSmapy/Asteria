# CLI reference

Entry point: `asteria` (`asteria.cli:main`).

```bash
asteria --version
asteria info
asteria run --config config/default.yaml
asteria run --config config/test.yaml
```

Inside Docker:

```bash
docker compose run --rm dev asteria run --config config/test.yaml
```
