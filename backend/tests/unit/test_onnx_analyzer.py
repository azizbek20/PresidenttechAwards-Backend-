"""OnnxAnalyzer session options (no real model needed)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest


class _FakeIO:
    name = "input"
    shape = [1, 5]


class _FakeSession:
    created: list[Any] = []

    def __init__(self, path: str, sess_options: Any = None, providers: Any = None) -> None:
        _FakeSession.created.append(sess_options)

    def get_inputs(self) -> list[_FakeIO]:
        return [_FakeIO()]

    def get_outputs(self) -> list[_FakeIO]:
        return [_FakeIO()]


def test_thread_counts_are_explicit_so_onnxruntime_never_pins_cpu_affinity(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """On Vercel/Lambda, ORT's default thread pool fails pthread_setaffinity_np
    and the function drops the connection; explicit counts skip the pinning."""
    import onnxruntime as ort

    from app.analysis.analyzer import OnnxAnalyzer
    from app.analysis.catalog import get_type

    _FakeSession.created.clear()
    monkeypatch.setattr(ort, "InferenceSession", _FakeSession)
    skin = get_type("skin")
    assert skin is not None

    OnnxAnalyzer(skin, tmp_path / "skin.onnx")

    (options,) = _FakeSession.created
    assert options is not None
    assert options.intra_op_num_threads >= 1
    assert options.inter_op_num_threads >= 1
