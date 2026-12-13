#!/usr/bin/env bash
set -eu
p=${1:-linux-release}
bash scripts/build_native.sh "$p"
ctest --test-dir "build/$p" --output-on-failure
