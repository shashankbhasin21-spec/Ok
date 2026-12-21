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

## Free Wan 2.2 via Hugging Face (`wan22-hf-space`)

`.mcp.json` also registers the community Space
[`zerogpu-aoti/wan2-2-fp8da-aoti-faster`](https://huggingface.co/spaces/zerogpu-aoti/wan2-2-fp8da-aoti-faster)
(Wan 2.2 14B image-to-video, Lightning LoRA, fp8) through its Gradio MCP endpoint.
One tool: `wan2_2_fp8da_aoti_faster_generate_video` (input image URL + prompt,
~3.5 s clip by default, well below 4K).

- It runs on Hugging Face ZeroGPU: free, but with a small daily GPU quota per
  IP address, or per account when a token is sent. Shared cloud IPs are often
  already over the anonymous quota ("You have exceeded your ZeroGPU runs limit").
- For account quota, send a Hugging Face read token as
  `"headers": {"X-HF-Authorization": "Bearer ${HF_TOKEN}"}` (the header
  `gradio_client` uses). Never commit the token.
- It is a community Space bypassing the gateway: no QC, no cost metrics, and
  prompts and images go to a third party. Availability can change at any time.
  Use it for drafts, not as production capacity.

## Cursor / other MCP clients

Point the custom MCP command at `python -m mcp_server.server` with the env vars above.
All generation requests enter through the gateway — the single control plane for Instagram/YouTube automation.
