#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "==> Checking build dependencies (rgbds, git, python3)..."
if ! command -v rgbasm >/dev/null 2>&1; then
  if [[ "$(uname -s)" == "Darwin" ]]; then
    if ! command -v brew >/dev/null 2>&1; then
      echo "Homebrew is required on macOS to install rgbds. Install Homebrew first." >&2
      exit 1
    fi
    echo "==> Installing rgbds via Homebrew..."
    brew install rgbds
  else
    echo "rgbds (rgbasm) is not installed. Please install rgbds >= 0.6.0." >&2
    exit 1
  fi
fi

if [[ ! -d "$ROOT_DIR/pokecrystal/.git" ]]; then
  echo "==> Cloning pret/pokecrystal (shallow)..."
  git clone --depth 1 https://github.com/pret/pokecrystal.git "$ROOT_DIR/pokecrystal"
fi

mkdir -p "$ROOT_DIR/web/vendor" "$ROOT_DIR/web/rom"

if [[ ! -f "$ROOT_DIR/web/vendor/binjgb.js" || ! -f "$ROOT_DIR/web/vendor/binjgb.wasm" ]]; then
  echo "==> Fetching prebuilt binjgb WebAssembly runtime..."
  BINJGB_BASE_URL="https://binji.github.io/binjgb"
  if curl -fsSL "$BINJGB_BASE_URL/binjgb.js" -o "$ROOT_DIR/web/vendor/binjgb.js" && \
     curl -fsSL "$BINJGB_BASE_URL/binjgb.wasm" -o "$ROOT_DIR/web/vendor/binjgb.wasm"; then
    echo "==> Downloaded binjgb.js and binjgb.wasm."
  else
    echo "==> Fallback: fetching binjgb from jsDelivr / GitHub pages..."
    curl -fsSL "https://raw.githubusercontent.com/binji/binjgb/gh-pages/binjgb.js" -o "$ROOT_DIR/web/vendor/binjgb.js"
    curl -fsSL "https://raw.githubusercontent.com/binji/binjgb/gh-pages/binjgb.wasm" -o "$ROOT_DIR/web/vendor/binjgb.wasm"
  fi
fi

echo "==> Generating initial Pokémon Crystal — Mt. Silver Dream Edition ROM..."
python3 "$ROOT_DIR/scripts/generate_seed.py"

echo "==> Starting server on http://localhost:8080 ..."
exec python3 "$ROOT_DIR/server.py"