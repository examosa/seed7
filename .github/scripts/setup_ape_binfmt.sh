#!/usr/bin/env bash
set -euo pipefail

APE_LOADER="${1:?Usage: setup_ape_binfmt.sh <ape_loader_path>}"

if [ ! -f "$APE_LOADER" ]; then
  echo "error: APE loader not found at $APE_LOADER" >&2
  exit 1
fi

if [ -d /proc/sys/fs/binfmt_misc ]; then
  for entry in /proc/sys/fs/binfmt_misc/cli /proc/sys/fs/binfmt_misc/wine; do
    if [ -e "$entry" ]; then
      echo -1 | sudo tee "$entry" >/dev/null || true
    fi
  done
  sudo cp "$APE_LOADER" /usr/bin/ape
  sudo chmod +x /usr/bin/ape
  echo ':APE:M::MZqFpD::/usr/bin/ape:' | sudo tee /proc/sys/fs/binfmt_misc/register >/dev/null || true
  echo ':APE-jart:M::jartsr::/usr/bin/ape:' | sudo tee /proc/sys/fs/binfmt_misc/register >/dev/null || true
fi
