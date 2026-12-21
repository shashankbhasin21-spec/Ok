"""Wan 2.2 adapter must only pass --size values upstream generate.py accepts."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from worker.adapters.base import GenerateRequest
from worker.adapters.wan import WAN_MODELS, WanAdapter

# Copy of SUPPORTED_SIZES in Wan-Video/Wan2.2 wan/configs/__init__.py
# (checked at commit 1ea34ff). generate.py asserts size membership per task.
UPSTREAM_SUPPORTED_SIZES = {
    "t2v-A14B": ("720*1280", "1280*720", "480*832", "832*480"),
    "i2v-A14B": ("720*1280", "1280*720", "480*832", "832*480"),
    "ti2v-5B": ("704*1280", "1280*704"),
}

WAN_REPO = Path(__file__).resolve().parents[2] / "third_party" / "Wan2.2"


def _req(aspect_ratio: str, tmp_path: Path) -> GenerateRequest:
    return GenerateRequest(
        job_id="j1",
        scene_index=0,
        engine="wan",
        task="text-to-video",
        prompt="a lighthouse at dusk",
        aspect_ratio=aspect_ratio,
        output_path=str(tmp_path / "out.mp4"),
    )


@pytest.mark.parametrize("model", sorted(WAN_MODELS))
@pytest.mark.parametrize("aspect_ratio", ["9:16", "16:9", "4:5"])
def test_size_is_supported_upstream(model, aspect_ratio, tmp_path):
    adapter = WanAdapter(model_cache=tmp_path)
    size = adapter._size_arg(_req(aspect_ratio, tmp_path), model)
    assert size in UPSTREAM_SUPPORTED_SIZES[WAN_MODELS[model]["task"]]


@pytest.mark.parametrize("model", sorted(WAN_MODELS))
def test_portrait_ratios_render_portrait(model, tmp_path):
    adapter = WanAdapter(model_cache=tmp_path)
    for aspect_ratio in ("9:16", "4:5"):
        w, h = map(int, adapter._size_arg(_req(aspect_ratio, tmp_path), model).split("*"))
        assert h > w


def test_square_is_refused_before_launching_generate(tmp_path, monkeypatch):
    repo = tmp_path / "Wan2.2"
    repo.mkdir()
    (repo / "generate.py").write_text("")
    ckpt = tmp_path / "cache" / "wan" / "Wan2.2-TI2V-5B"
    ckpt.mkdir(parents=True)
    (ckpt / "weights.bin").write_text("x")

    def _no_subprocess(*a, **k):
        raise AssertionError("generate.py must not be launched for 1:1")

    monkeypatch.setattr("worker.adapters.wan.subprocess.Popen", _no_subprocess)
    adapter = WanAdapter(model_cache=tmp_path / "cache", repo_path=repo)
    result = adapter.generate(_req("1:1", tmp_path), cancel_flag=lambda: False)
    assert not result.ok
    assert result.error_category == "unsupported_aspect_ratio"


@pytest.mark.skipif(
    not (WAN_REPO / "wan" / "configs" / "__init__.py").exists(),
    reason="Wan2.2 not cloned into third_party/ (run scripts/install_wan22.sh)",
)
def test_copied_sizes_match_cloned_upstream():
    # Parse, never import: importing wan.configs pulls in torch.
    tree = ast.parse((WAN_REPO / "wan" / "configs" / "__init__.py").read_text())
    upstream = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "SUPPORTED_SIZES" for t in node.targets
        ):
            upstream = ast.literal_eval(node.value)
    assert upstream is not None
    for task, sizes in UPSTREAM_SUPPORTED_SIZES.items():
        assert tuple(upstream[task]) == sizes
