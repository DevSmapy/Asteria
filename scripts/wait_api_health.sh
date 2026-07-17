#!/usr/bin/env bash
set -eu
for _ in $(seq 1 30); do
  if curl -fsS "http://127.0.0.1:8000/health"; then
    echo
    exit 0
  fi
  sleep 1
done
echo "API health check timed out" >&2
exit 1
