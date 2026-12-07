#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export GOCACHE="$ROOT/.cache/go-build"
export GOMODCACHE="$ROOT/.cache/go-mod"
mkdir -p "$ROOT/bin" "$GOCACHE" "$GOMODCACHE"
cd "$ROOT/chain"
go build -o "$ROOT/bin/yidengd" ./exampled
