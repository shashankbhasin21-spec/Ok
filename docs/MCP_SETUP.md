# MCP Setup

The MCP server is a thin client over the gateway. It does not run inference.

```bash
export VIDEO_GATEWAY_URL=http://127.0.0.1:8080
export API_KEY=your-key
python -m mcp_server.server
```

## Tools

| Tool | Purpose |
|------|---------|
| `video_generate` | Text → video via gateway |
| `video_generate_from_image` | Image → video |
| `video_extend` | Extend video (routes to LTX when ready) |
| `video_status` | Job status; READY only after QC |
| `video_cancel` | Cancel |
| `video_download` | Download URL for READY assets |
| `video_list_jobs` | List jobs |
| `video_provider_status` | Engine readiness |
| `video_gateway_health` | `/health` |
| `video_metrics` | Metrics |

## Claude Code

`.mcp.json` at the repo root registers this server as `video-gateway`. It holds
no secrets: `API_KEY` and `VIDEO_GATEWAY_URL` (default `http://127.0.0.1:8080`)
come from your shell.

```bash
pip install -e ".[video]"            # the MCP needs httpx
scripts/install_wan22.sh             # Wan 2.2 code for the GPU worker (pinned commit)
export API_KEY=your-key VIDEO_GATEWAY_URL=http://127.0.0.1:8080
claude                               # approve "video-gateway" when asked; check with /mcp
```

Installing Wan 2.2 does not make generation available: `video_provider_status`
shows `wan` as `GPU_UNAVAILABLE` or `MODEL_NOT_INSTALLED` until a CUDA worker has
the weights (`scripts/install_wan22.sh --deps --weights` on that machine), and
jobs fail with `GENERATION BLOCKED — NO COMPATIBLE GPU WORKER` instead of
returning a fake video.

## Cursor / other MCP clients

Point the custom MCP command at `python -m mcp_server.server` with the env vars above.
All generation requests enter through the gateway — the single control plane for Instagram/YouTube automation.
