#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
TEMP_ROOT="${RUNNER_TEMP:-${TMPDIR:-/tmp}}"

mkdir -p "$TEMP_ROOT"
TEST_DIR="$(mktemp -d "${TEMP_ROOT}/seed7-cosmo-test.XXXXXX")"
trap 'rm -rf "$TEST_DIR"' EXIT

cp "$REPO_ROOT/bin/s7.com" "$TEST_DIR/s7.com"
cp "$REPO_ROOT/bin/s7c.com" "$TEST_DIR/s7c.com"
cp "$REPO_ROOT/prg/hello.sd7" "$REPO_ROOT/prg/chkint.sd7" "$SCRIPT_DIR/test_zip.sd7" "$TEST_DIR/"

(
  cd "$TEST_DIR"
  unset SEED7_LIBRARY
  ./s7.com -q hello.sd7
  /bin/sh ./s7.com -q hello.sd7
  ./s7.com -q chkint.sd7 >/dev/null
  ./s7.com -q test_zip.sd7
  ./s7c.com -b "$REPO_ROOT/bin" hello.sd7
  ./hello
)

python3 "$SCRIPT_DIR/verify_ape.py" \
  "$REPO_ROOT/bin/s7.com:$REPO_ROOT/bin/s7" \
  "$REPO_ROOT/bin/s7.com:$TEST_DIR/s7.com" \
  "$REPO_ROOT/bin/s7c.com:$REPO_ROOT/bin/s7c" \
  "$REPO_ROOT/bin/s7c.com:$TEST_DIR/s7c.com"
