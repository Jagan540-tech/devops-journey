#!/usr/bin/env bash
# Phase 6 - Push CPU to 100% for 4 minutes so the HighCPUUsage alert goes FIRING
set -euo pipefail
command -v stress-ng >/dev/null || sudo apt-get install -y stress-ng
stress-ng --cpu "$(nproc)" --cpu-load 100 --timeout 240s --metrics-brief
