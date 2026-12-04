#!/usr/bin/env bash
# Deploy Cube Arena to Onyx testnet under your own namespace.
# usage: ./deploy.sh <gnokey key name> <your g1 address>
set -euo pipefail
KEY=${1:?key name}; ADDR=${2:?g1 address}
REMOTE=${REMOTE:-https://rpc.onyx.testnets.gno.land:443}; CHAIN=${CHAIN:-onyx-1}
OUT=$(mktemp -d); cp -r p r "$OUT/"
P="gno.land/p/$ADDR/cube"; R="gno.land/r/$ADDR/cubearena"
grep -rl "gno.land/p/cubearena/cube" "$OUT" | xargs sed -i "s#gno.land/p/cubearena/cube#$P#g"
grep -rl "gno.land/r/cubearena/arena" "$OUT" | xargs sed -i "s#gno.land/r/cubearena/arena#$R#g"
sed -i 's/^package arena$/package cubearena/' "$OUT/r/arena/"*.gno
echo "Deploying $P"
gnokey maketx addpkg -pkgpath "$P" -pkgdir "$OUT/p/cube" -gas-fee 60000ugnot -gas-wanted 60000000 \
  -broadcast -chainid "$CHAIN" -remote "$REMOTE" ${GNOKEY_FLAGS:-} "$KEY"
echo "Deploying $R"
gnokey maketx addpkg -pkgpath "$R" -pkgdir "$OUT/r/arena" -gas-fee 80000ugnot -gas-wanted 80000000 \
  -broadcast -chainid "$CHAIN" -remote "$REMOTE" ${GNOKEY_FLAGS:-} "$KEY"
echo "Live: https://onyx.testnets.gno.land/r/$ADDR/cubearena"
