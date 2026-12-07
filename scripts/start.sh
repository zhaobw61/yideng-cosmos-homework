#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec "$ROOT/bin/yidengd" start --home "$ROOT/data/token-node" --minimum-gas-prices 0uyd --rpc.laddr tcp://127.0.0.1:28657 --p2p.laddr tcp://127.0.0.1:28656 --rpc.pprof_laddr localhost:6260 --grpc.address 127.0.0.1:9290
