#!/usr/bin/env bash
set -eu
p=${1:-linux-release}
python3 cpp/deps.py
cmake --preset "$p"
cmake --build "build/$p" --parallel 2
