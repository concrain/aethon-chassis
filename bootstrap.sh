#!/usr/bin/env bash
# Clone the aethon sidecar family into the layout the pixi.toml path dependencies expect:
#
#   <root>/infra/sidecar/<package>     (chassis, redis, otel, ...)
#   <root>/infra/db/schema-driven      (aethon-schema-driven-postgres)
#
# Usage: ./bootstrap.sh [root-dir]   (default: ./aethon)
set -euo pipefail
ROOT="${1:-aethon}"
GH="https://github.com/concrain"
SIDECARS=(chassis circuit-breaker deadlock heartbeat idempotent-consumer idempotent-producer otel
          rabbitmq redis resilience rule-registry schema-validator state-machine stream-consumer template-pattern)
mkdir -p "$ROOT/infra/sidecar" "$ROOT/infra/db"
for p in "${SIDECARS[@]}"; do
  [ -d "$ROOT/infra/sidecar/$p/.git" ] || git clone "$GH/aethon-$p.git" "$ROOT/infra/sidecar/$p"
done
[ -d "$ROOT/infra/db/schema-driven/.git" ] || git clone "$GH/aethon-schema-driven-postgres.git" "$ROOT/infra/db/schema-driven"
echo
echo "Layout ready under $ROOT/. Next:"
echo "  cd $ROOT/infra/sidecar/chassis && pixi install && pixi run test"
