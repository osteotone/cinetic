#!/usr/bin/env bash
# Set up only Studio in this checkout. Leave global Python and Codex settings alone.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v ffprobe >/dev/null || ! ffmpeg -hide_banner -encoders 2>/dev/null | grep -w libx264 >/dev/null; then
  echo "Install FFmpeg with ffprobe and libx264, then rerun setup. See examples/hello-world/README.md." >&2
  exit 1
fi
if [[ ! -x .venv/bin/python ]]; then
  "${PYTHON:-python3}" -m venv .venv
fi
.venv/bin/python -m pip install --only-binary=:all: -r requirements-studio.txt
.venv/bin/python -m pip check
.venv/bin/python - <<'PY'
from pathlib import Path
import sys

skill = Path(".agents/skills/cinetic-studio")
if not (skill / "SKILL.md").is_file():
    raise SystemExit("The repository skill is missing. Check out this branch with symlink support.")
sys.path.insert(0, str(skill / "scripts"))
import cv2, numpy, scipy, skia, uharfbuzz
import lettering, stage

print(f"Studio is ready in {Path(sys.prefix)}. Use $cinetic-studio in Codex.")
PY
