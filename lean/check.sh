#!/bin/sh
set -eu
cd "$(dirname "$0")"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
export LEAN_PATH="$out"
lean --version
for module in Cut Reduction Kernel Examples Sharp Equality; do
  lean -j 1 -DwarningAsError=true -o "$out/$module.olean" "$module.lean"
done
