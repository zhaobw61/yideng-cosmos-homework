#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$ROOT/bin/yidengd"
CHAIN_HOME="$ROOT/data/token-node"
if [ -f "$CHAIN_HOME/.initialized" ]; then
  echo "链已初始化；保留现有数据。"
  exit 0
fi
if [ -f "$CHAIN_HOME/config/genesis.json" ]; then
  echo "发现未完成的初始化，请先检查 data/token-node；不会自动覆盖。" >&2
  exit 1
fi
"$BIN" init yd-validator --chain-id yideng-token-1 --home "$CHAIN_HOME" >/dev/null
for name in alice bob; do
  "$BIN" keys add "$name" --home "$CHAIN_HOME" --keyring-backend test > /dev/null 2>&1
  amount=1000000000uyd
  if [ "$name" = bob ]; then amount=100000000uyd; fi
  "$BIN" genesis add-genesis-account "$name" "$amount" --home "$CHAIN_HOME" --keyring-backend test >/dev/null
done
python3 - "$CHAIN_HOME" <<'PY'
import json, pathlib, sys
home = pathlib.Path(sys.argv[1])
p = home / 'config/genesis.json'
g = json.loads(p.read_text())
def replace(v):
    if isinstance(v, dict): return {k: replace(x) for k, x in v.items()}
    if isinstance(v, list): return [replace(x) for x in v]
    return 'uyd' if v == 'stake' else v
g = replace(g)
g['app_state']['bank']['denom_metadata'] = [{
    'description': 'Yideng Chain native token',
    'denom_units': [{'denom': 'uyd', 'exponent': 0, 'aliases': []}, {'denom': 'ydcoin', 'exponent': 6, 'aliases': []}],
    'base': 'uyd', 'display': 'ydcoin', 'name': 'Yideng', 'symbol': 'YD'
}]
p.write_text(json.dumps(g, indent=2))
p = home / 'config/app.toml'
s = p.read_text().replace('minimum-gas-prices = "0stake"', 'minimum-gas-prices = "0uyd"')
p.write_text(s)
PY
"$BIN" genesis gentx alice 100000000uyd --chain-id yideng-token-1 --home "$CHAIN_HOME" --keyring-backend test >/dev/null
"$BIN" genesis collect-gentxs --home "$CHAIN_HOME" >/dev/null
"$BIN" genesis validate-genesis --home "$CHAIN_HOME"
touch "$CHAIN_HOME/.initialized"
echo "初始化完成：yideng-token-1，1 YD = 1000000 uyd"
