#!/usr/bin/env bash
set -euo pipefail

npx changeset version
npm install --package-lock-only
python scripts/sync_versions.py
