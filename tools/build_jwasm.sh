#!/usr/bin/env bash
# Build the free MASM-compatible assembler JWasm from a fixed commit.
# Result: tools/jwasm (ignored by git). Needs git, make and gcc.
set -euo pipefail

COMMIT=b2d472062b3f588060b94ac21507558f62791e02
TOOLS="$(cd "$(dirname "$0")" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK"
cd "$WORK"
git fetch -q --depth 1 https://github.com/Baron-von-Riedesel/JWasm.git "$COMMIT"
git checkout -q FETCH_HEAD
make -s -f GccUnix.mak
cp build/GccUnixR/jwasm "$TOOLS/jwasm"
echo "Built $TOOLS/jwasm"
