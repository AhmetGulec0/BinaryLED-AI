#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Reuse installed packages read-only; do not install into the source environment.
export PYTHONDONTWRITEBYTECODE=1
PYTHON="${BINARYLED_PYTHON:-/home/mazedrone/MazeDroneAI/training-venv/bin/python}"
"$PYTHON" -u scripts/train.py --general-seconds 140 --deployment-seconds 180
"$PYTHON" scripts/export_int8.py
g++ -O2 -std=c++17 scripts/native_test.cpp firmware/tiny_runtime.cpp -o results/native_test
./results/native_test > results/native_predictions.csv 2> results/native_workspace.txt
"$PYTHON" scripts/check_results.py
g++ -std=c++17 -fsanitize=address,undefined scripts/protocol_test.cpp -o results/protocol_test
./results/protocol_test > results/protocol_test.txt
"$PYTHON" scripts/package_wokwi.py
"$PYTHON" scripts/write_report.py
