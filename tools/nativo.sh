#!/usr/bin/env bash
# Compilación local para macOS y Linux con dependencias ya instaladas.
set -euo pipefail
cd "$(dirname "$0")/.."
system="$(uname -s)"
args=()
case "$system" in
  Darwin)
    cpu="${1:-$(uname -m)}"
    case "$cpu" in
      arm64|x86_64) args+=("-DCMAKE_OSX_ARCHITECTURES=$cpu");;
      *) echo "Usa arm64 o x86_64"; exit 2;;
    esac
    ;;
  Linux)
    cpu="$(uname -m)"
    if [[ -n "${ISLA_SYSROOT:-}" ]]; then args+=("-DCMAKE_SYSROOT=$ISLA_SYSROOT"); fi
    if [[ "$cpu" != x86_64 ]]; then echo "Se requiere Linux x86_64"; exit 2; fi
    ;;
  *) echo "En Windows utiliza tools/motor.ps1"; exit 2;;
esac
build="build/isla-$system-$cpu"
python="${PYTHON:-python3}"
"$python" -c 'from PIL import Image'
cmake -S . -B "$build" -DCMAKE_BUILD_TYPE=Release "-DPython3_EXECUTABLE=$(command -v "$python")" "${args[@]}"
cmake --build "$build" --config Release --parallel 4
ctest --test-dir "$build" -C Release --output-on-failure
cpack --config "$build/CPackConfig.cmake" -C Release -B "dist/nativo/$cpu"
