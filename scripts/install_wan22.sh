#!/usr/bin/env bash
# Install Wan 2.2 (https://github.com/Wan-Video/Wan2.2) for the GPU worker.
#
#   scripts/install_wan22.sh                 # clone code only (any machine)
#   scripts/install_wan22.sh --deps          # + upstream Python deps (GPU box)
#   scripts/install_wan22.sh --weights       # + TI2V-5B weights into MODEL_CACHE
#
# The clone is pinned to WAN22_REF, the commit the worker's Wan adapter was
# checked against (CLI flags and SUPPORTED_SIZES). Override at your own risk.
# Code lands in WAN_REPO (gitignored). Weights are never committed.
# Generation still needs a CUDA GPU worker; the MCP only talks to the gateway.
set -euo pipefail

WAN22_URL="${WAN22_URL:-https://github.com/Wan-Video/Wan2.2.git}"
WAN22_REF="${WAN22_REF:-1ea34ff48f87168174e12956e200b1d908b1c5ff}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WAN_REPO="${WAN_REPO:-$ROOT/third_party/Wan2.2}"

deps=0
weights=0
for arg in "$@"; do
  case "$arg" in
    --deps) deps=1 ;;
    --weights) weights=1 ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

if [ ! -d "$WAN_REPO/.git" ]; then
  mkdir -p "$WAN_REPO"
  git -C "$WAN_REPO" init -q
  git -C "$WAN_REPO" remote add origin "$WAN22_URL"
fi
git -C "$WAN_REPO" fetch -q --depth 1 origin "$WAN22_REF"
git -C "$WAN_REPO" checkout -q --detach FETCH_HEAD
echo "Wan 2.2 code: $WAN_REPO @ $(git -C "$WAN_REPO" rev-parse --short HEAD)"

if [ "$deps" = 1 ]; then
  if ! command -v nvidia-smi >/dev/null 2>&1; then
    echo "No NVIDIA GPU found: skipping --deps (torch + flash_attn need CUDA)." >&2
  else
    # flash_attn builds against the installed torch, so install it last.
    grep -v '^flash_attn' "$WAN_REPO/requirements.txt" > "$WAN_REPO/.requirements-no-fa.txt"
    python -m pip install -r "$WAN_REPO/.requirements-no-fa.txt"
    python -m pip install flash-attn --no-build-isolation
  fi
fi

if [ "$weights" = 1 ]; then
  python "$ROOT/scripts/setup_models.py" --engine wan
fi

cat <<EOF

Next:
  GPU worker:  WAN_REPO=$WAN_REPO uvicorn worker.main:app --port 8090
  Gateway:     VIDEO_WORKER_URL=http://<worker>:8090 uvicorn gateway.main:app --port 8080
  MCP:         registered in .mcp.json as "video-gateway" (needs VIDEO_GATEWAY_URL, API_KEY)
EOF
