#!/usr/bin/env bash
set -euo pipefail

COSMOCC_VERSION="${1:?Usage: install_cosmocc.sh <version> <dest_dir>}"
COSMOCC_DIR="${2:?Usage: install_cosmocc.sh <version> <dest_dir>}"
TEMP_ROOT="${RUNNER_TEMP:-${TMPDIR:-/tmp}}"
ARCHIVE="${TEMP_ROOT}/cosmocc-${COSMOCC_VERSION}.zip"

trap 'rm -f "$ARCHIVE"' EXIT

mkdir -p "$COSMOCC_DIR" "$TEMP_ROOT"
curl -fSL -o "$ARCHIVE" \
  "https://github.com/jart/cosmopolitan/releases/download/${COSMOCC_VERSION}/cosmocc-${COSMOCC_VERSION}.zip"
unzip -q -o "$ARCHIVE" -d "$COSMOCC_DIR"
chmod +x "$COSMOCC_DIR"/bin/*
