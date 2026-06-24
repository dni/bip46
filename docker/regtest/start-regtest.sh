#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

docker compose up -d

echo "waiting for bitcoind..."
docker compose exec bitcoind bash -c "
  until bitcoin-cli --rpccookiefile=/root/.bitcoin/regtest/.cookie -regtest getblockchaininfo &>/dev/null; do
    sleep 1
  done
"

echo "creating wallet and mining blocks..."
docker compose exec bitcoind bitcoin-cli \
  --rpccookiefile=/root/.bitcoin/regtest/.cookie -regtest \
  createwallet default || true

docker compose exec bitcoind bitcoin-cli \
  --rpccookiefile=/root/.bitcoin/regtest/.cookie -regtest \
  -generate 150

echo "waiting for electrs..."
until curl -sf http://localhost:3002/blocks/tip/height; do
  sleep 2
done
echo ""

echo "regtest ready — electrs at http://localhost:3002"
