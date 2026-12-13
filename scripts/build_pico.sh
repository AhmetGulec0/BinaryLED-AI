#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PICO_SDK_PATH="${PICO_SDK_PATH:-/home/mazedrone/BinaryLED-tools/pico-sdk}"
cmake -S . -B build/pico2 -G Ninja -DPICO_BOARD=pico2 -DCMAKE_BUILD_TYPE=Release
cmake --build build/pico2 -j 4
mkdir -p delivery/phase2
cp build/pico2/BinaryLED-AI.uf2 build/pico2/BinaryLED-AI.elf build/pico2/BinaryLED-AI.elf.map delivery/phase2/
arm-none-eabi-size -A delivery/phase2/BinaryLED-AI.elf > delivery/phase2/size.txt
arm-none-eabi-nm -S --size-sort delivery/phase2/BinaryLED-AI.elf > delivery/phase2/symbols.txt
