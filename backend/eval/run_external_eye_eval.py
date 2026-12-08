"""External-eye accuracy eval: Claude through the backend's own screening path.

Mirrors ``eval/run_claude_eval.py`` and the pre-Claude steps of
``POST /api/v1/analyze`` (``analysis_type=external_eye``) — byte-size cap,
empty check, magic-byte format sniff, Pillow RGB decode + EXIF transpose, and
the production quality gate — before calling ``ClaudeExternalEyeAnalyzer``
unchanged. Run from ``backend/``::

    python eval/run_external_eye_eval.py \\
        --labels eval/data/external_eye_mendeley/labels.csv

Expected CSV columns (paths relative to the CSV)::

    image_path,true_code,proxy,source_class,sha256

Cost and safety:

* Each image that passes the quality gate is one **billed** Claude call. The
  script prints settings and an upper-bound cost estimate before sending
  anything, and above ``--max-cost`` (default $10) it refuses unless ``--yes``
  is given (exit code 3). ``--limit N`` runs a small pilot first.
* At most ``--concurrency`` (default 2) calls are in flight.
* **Only the image bytes reach Claude** (with EXIF/XMP/comments stripped inside
  ``prepare_jpeg``). Never the file name, folder, label, class, or hash.
* One HTTP attempt per call, no retries (``ClaudeHTTPClient``).
* Settings come from the environment and ``.env`` in the working directory,
  identical to ``run_claude_eval.py``.

Fixed prediction rule:

* ``UNGRADABLE`` if the quality gate stops the image (confusion-matrix column
  ``GATE``), or if Claude returns ``gradable=false`` or ``image_type="other"``
  (column ``UNGRADABLE``).
* Otherwise ``top_finding``.
* An API, timeout, validation, or local-file error counts as a failure (column
  ``ERROR``), never as ``normal``.

Writes ``eval/results/<date>-<model>-external-eye.json`` and ``.md`` without
overwriting existing files. Appends completed results to a ``.partial.jsonl``
file during the run and deletes it once the report is written.
"""

import argparse
import asyncio
import csv
import io
import json
import math
import sys
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

# No `from __future__ import annotations`: the tests load this file by path
# without registering it in sys.modules, and dataclasses with string
# annotations look their module up there.

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

#: USD per million tokens, (input, output). Override with --price-in/--price-out.
PRICES: dict[str, tuple[float, float]] = {
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-opus-5-5": (4.0, 20.0),
}
DEFAULT_MAX_COST = 10.0
DEFAULT_CONCURRENCY = 2
DEFAULT_OUT = BACKEND / "eval" / "results"

EVAL_CLASSES = ("normal", "cataract", "conjunctivitis", "ptosis")
OUT_OF_CATALOGUE = "out_of_catalogue"
PROXY_CLASSES = frozenset({"ptosis"})
UNGRADABLE = "UNGRADABLE"
ERROR = "ERROR"
GATE = "GATE"

_COLUMNS = ("image_path", "true_code", "proxy", "source_class", "sha256")
_READ_CHUNK = 1024 * 1024


@dataclass(frozen=True)
class LabelRow:
    image_path: Path
    true_code: str
    proxy: bool
    source_class: str
    sha256: str


@dataclass
class ImageResult:
    image: str  # file name only: never a directory path
    true_code: str
    proxy: bool
    source_class: str
    prediction: str | None  # top_finding, "UNGRADABLE", or None on error
    outcome: str  # top_finding, "UNGRADABLE", "GATE", or "ERROR"
    image_type: str | None
    gradable: bool | None
    top_probability: float | None
    quality_ok: bool | None  # None if rejected before the quality gate
    called_claude: bool
    latency_ms: float | None
    input_tokens: int
    output_tokens: int
    error: str | None  # "too_large" | "invalid_image" | exception class name


# ---------------------------------------------------------------------------
# helpers & inputs
# ---------------------------------------------------------------------------


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    """Wilson score interval for ``k`` successes out of ``n``; ``None`` if n == 0."""
    if n == 0:
        return None
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def display_code(code: str) -> str:
    """Always render proxy classes with the word 'proxy' next to them."""
    return f"{code} (proxy)" if code in PROXY_CLASSES else code


def prompt_version_from_model_version(model_version: str) -> str:
    """Extract the prompt version portion from ``analyzer.model_version``."""
    if "/" in model_version:
        return model_version.split("/", 1)[1]
    return "unknown"


def read_labels(csv_path: Path) -> list[LabelRow]:
    """Parse ``labels.csv``; raise ``ValueError`` naming the bad column or line."""
    from app.analysis.claude_analyzer import EXTERNAL_EYE_CODES

    valid_codes = set(EXTERNAL_EYE_CODES) | {OUT_OF_CATALOGUE}
    with Path(csv_path).open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        header = [name.strip() for name in (reader.fieldnames or [])]
        for column in _COLUMNS:
            if column not in header:
                raise ValueError(f"{Path(csv_path).name}: missing column {column!r}")
        reader.fieldnames = header
        rows: list[LabelRow] = []
        for line, record in enumerate(reader, start=2):  # header is line 1
            values = {c: (record.get(c) or "").strip() for c in _COLUMNS}
            for column in ("image_path", "source_class", "sha256"):
                if not values[column]:
                    raise ValueError(f"line {line}: {column} is empty")
            true_code = values["true_code"]
            if true_code not in valid_codes:
                raise ValueError(f"line {line}: unknown true_code {true_code!r}")
            proxy_raw = values["proxy"].lower()
            if proxy_raw not in ("true", "false"):
                raise ValueError(f"line {line}: proxy {values['proxy']!r} must be true/false")
            path = Path(values["image_path"])
            if not path.is_absolute():
                path = Path(csv_path).parent / path
            rows.append(
                LabelRow(
                    image_path=path,
                    true_code=true_code,
                    proxy=(proxy_raw == "true"),
                    source_class=values["source_class"],
                    sha256=values["sha256"],
                )
            )
    return rows


# ---------------------------------------------------------------------------
# cost
# ---------------------------------------------------------------------------


def estimate_input_tokens(raw: bytes) -> int:
    """Upper-bound estimate of one external-eye request's input tokens (no API call)."""
    from PIL import Image

    from app.analysis.claude_analyzer import (
        SYSTEM_PROMPT,
        USER_INSTRUCTION,
        external_eye_json_schema,
    )
    from app.inference.claude_engine import prepare_jpeg

    with Image.open(io.BytesIO(prepare_jpeg(raw))) as prepared:
        width, height = prepared.size
    schema = json.dumps(external_eye_json_schema())
    text_chars = len(SYSTEM_PROMPT) + len(USER_INSTRUCTION) + len(schema)
    return math.ceil(width * height / 750) + math.ceil(text_chars / 3) + 100


def upper_bound_cost(
    input_tokens_total: int, n_calls: int, max_tokens: int, price_in: float, price_out: float
) -> float:
    """USD if every answer used all of ``max_tokens``."""
    return input_tokens_total * price_in / 1e6 + n_calls * max_tokens * price_out / 1e6


# ---------------------------------------------------------------------------
# production-mirrored screening path
# ---------------------------------------------------------------------------


def classify_assessment(
    assessment: dict[str, Any] | None, *, quality_ok: bool
) -> tuple[str, str]:
    """Fixed prediction rule returning ``(prediction, confusion_outcome)``."""
    if not quality_ok:
        return UNGRADABLE, GATE
    if assessment is None:
        return UNGRADABLE, UNGRADABLE
    if not assessment.get("gradable") or assessment.get("image_type") != "external_eye":
        return UNGRADABLE, UNGRADABLE
    top = str(assessment["top_finding"])
    return top, top


def _read_capped_file(path: Path, cap: int) -> bytes | None:
    """Stream-read up to ``cap`` bytes like ``_read_capped`` in ``api/predict.py``."""
    chunks: list[bytes] = []
    total = 0
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(_READ_CHUNK)
            if not chunk:
                break
            total += len(chunk)
            if total > cap:
                return None
            chunks.append(chunk)
    return b"".join(chunks)


def _read_and_check_local(
    path: Path, settings: Any
) -> tuple[bytes | None, str | None, bool | None]:
    """Mirror ``POST /api/v1/analyze`` pre-Claude steps: ``(raw, error, quality_ok)``."""
    import app.inference.preprocess as preprocess
    import app.inference.quality as quality
    import app.storage as storage

    raw = _read_capped_file(path, settings.max_upload_bytes)
    if raw is None:
        return None, "too_large", None
    if len(raw) == 0:
        return None, "invalid_image", None
    if storage.sniff_ext(raw) is None:
        return None, "invalid_image", None
    img = preprocess.load_rgb(raw)
    if img is None:
        return None, "invalid_image", None
    report = quality.assess(img, settings)
    return raw, None, bool(report.ok)


async def evaluate(
    rows: list[LabelRow],
    analyzer: Any,
    settings: Any,
    concurrency: int = DEFAULT_CONCURRENCY,
    on_result: Callable[[ImageResult], None] | None = None,
) -> list[ImageResult]:
    """Screen every row in input order. Only the raw image bytes reach Claude."""
    from app.analysis.catalog import get_type
    from app.analysis.claude_analyzer import external_eye_probs

    atype = get_type("external_eye")
    if atype is None:
        raise RuntimeError("external_eye missing from analysis catalogue")

    semaphore = asyncio.Semaphore(concurrency)
    calls_done = 0

    async def screen(row: LabelRow) -> ImageResult:
        fields: dict[str, Any] = {
            "image": row.image_path.name,
            "true_code": row.true_code,
            "proxy": row.proxy,
            "source_class": row.source_class,
            "prediction": None,
            "outcome": ERROR,
            "image_type": None,
            "gradable": None,
            "top_probability": None,
            "quality_ok": None,
            "called_claude": False,
            "latency_ms": None,
            "input_tokens": 0,
            "output_tokens": 0,
            "error": None,
        }
        try:
            raw, error, ok = await asyncio.to_thread(_read_and_check_local, row.image_path, settings)
            if error is not None:
                fields["error"] = error
                return ImageResult(**fields)
            fields["quality_ok"] = ok
            if not ok:
                prediction, outcome = classify_assessment(None, quality_ok=False)
                fields.update(prediction=prediction, outcome=outcome)
                return ImageResult(**fields)

            assert raw is not None
            fields["called_claude"] = True
            started = time.perf_counter()
            assessment, usage = await analyzer.assess_with_usage(raw)
            latency_ms = (time.perf_counter() - started) * 1000.0
            probs = external_eye_probs(assessment, atype)
            if probs is None:
                prediction, outcome = UNGRADABLE, UNGRADABLE
            else:
                prediction, outcome = classify_assessment(assessment, quality_ok=True)
            fields.update(
                prediction=prediction,
                outcome=outcome,
                image_type=assessment.get("image_type"),
                gradable=bool(assessment.get("gradable")),
                top_probability=float(assessment.get("probability", 0.0)),
                latency_ms=latency_ms,
                input_tokens=int(usage.get("input_tokens", 0)),
                output_tokens=int(usage.get("output_tokens", 0)),
            )
        except Exception as exc:  # noqa: BLE001 - isolate errors; never fall back to normal
            fields.update(error=type(exc).__name__, prediction=None, outcome=ERROR)
        return ImageResult(**fields)

    async def bounded(row: LabelRow) -> ImageResult:
        nonlocal calls_done
        async with semaphore:
            result = await screen(row)
        if on_result is not None:
            on_result(result)
        if result.called_claude:
            calls_done += 1
            if calls_done % 10 == 0:
                print(f"  ... {calls_done} Claude calls done", file=sys.stderr)
        return result

    return list(await asyncio.gather(*(bounded(row) for row in rows)))


# ---------------------------------------------------------------------------
# metrics
# ---------------------------------------------------------------------------


def _rate(k: int, n: int) -> float | None:
    return k / n if n else None


def _ci(k: int, n: int) -> list[float] | None:
    interval = wilson_ci(k, n)
    return list(interval) if interval else None


def _is_predicted_abnormal(result: ImageResult) -> bool:
    return (
        result.error is None
        and result.prediction is not None
        and result.prediction not in ("normal", UNGRADABLE)
    )


def summarize(results: list[ImageResult], price_in: float, price_out: float) -> dict[str, Any]:
    """Compute strict per-class, abnormal-vs-normal, confusion, OOC, and cost metrics."""
    import numpy as np

    from app.analysis.claude_analyzer import EXTERNAL_EYE_CODES

    n_images = len(results)
    in_catalogue = [r for r in results if r.true_code != OUT_OF_CATALOGUE]
    out_of_cat = [r for r in results if r.true_code == OUT_OF_CATALOGUE]

    n_errors = sum(1 for r in results if r.error is not None)
    error_counts = dict(Counter(r.error for r in results if r.error is not None))
    gate_stopped = sum(1 for r in results if r.outcome == GATE)
    ungradable_model = sum(1 for r in results if r.outcome == UNGRADABLE)
    ungradable_total = gate_stopped + ungradable_model

    # Strict per-class metrics (UNGRADABLE, GATE, and ERROR are failures; OOC excluded).
    extra_true = [
        c
        for c in EXTERNAL_EYE_CODES
        if c not in EVAL_CLASSES and any(r.true_code == c for r in in_catalogue)
    ]
    eval_order = list(EVAL_CLASSES) + extra_true
    per_class: dict[str, dict[str, Any]] = {}
    for code in eval_order:
        true_rows = [r for r in in_catalogue if r.true_code == code]
        n = len(true_rows)
        tp = sum(1 for r in true_rows if r.error is None and r.prediction == code)
        predicted = sum(1 for r in in_catalogue if r.error is None and r.prediction == code)
        per_class[code] = {
            "label": display_code(code),
            "proxy": code in PROXY_CLASSES,
            "n": n,
            "tp": tp,
            "predicted": predicted,
            "recall": _rate(tp, n),
            "recall_ci": _ci(tp, n),
            "precision": _rate(tp, predicted),
            "gate": sum(1 for r in true_rows if r.outcome == GATE),
            "ungradable_model": sum(1 for r in true_rows if r.outcome == UNGRADABLE),
            "error": sum(1 for r in true_rows if r.outcome == ERROR),
        }

    # Abnormal vs normal (in-catalogue only).
    true_abn = [r for r in in_catalogue if r.true_code != "normal"]
    true_norm = [r for r in in_catalogue if r.true_code == "normal"]
    abn_tp = sum(1 for r in true_abn if _is_predicted_abnormal(r))
    abn_fn_normal = sum(1 for r in true_abn if r.error is None and r.prediction == "normal")
    abn_ungrad = sum(1 for r in true_abn if r.outcome == UNGRADABLE)
    abn_gate = sum(1 for r in true_abn if r.outcome == GATE)
    abn_err = sum(1 for r in true_abn if r.outcome == ERROR)

    norm_tn = sum(1 for r in true_norm if r.error is None and r.prediction == "normal")
    norm_fp = sum(1 for r in true_norm if _is_predicted_abnormal(r))
    norm_ungrad = sum(1 for r in true_norm if r.outcome == UNGRADABLE)
    norm_gate = sum(1 for r in true_norm if r.outcome == GATE)
    norm_err = sum(1 for r in true_norm if r.outcome == ERROR)

    abnormal_vs_normal = {
        "n_abnormal": len(true_abn),
        "n_normal": len(true_norm),
        "tp": abn_tp,
        "fn_normal": abn_fn_normal,
        "abnormal_ungradable": abn_ungrad,
        "abnormal_gate": abn_gate,
        "abnormal_error": abn_err,
        "tn": norm_tn,
        "fp": norm_fp,
        "normal_ungradable": norm_ungrad,
        "normal_gate": norm_gate,
        "normal_error": norm_err,
        "sensitivity_strict": _rate(abn_tp, len(true_abn)),
        "sensitivity_strict_ci": _ci(abn_tp, len(true_abn)),
        "specificity_strict": _rate(norm_tn, len(true_norm)),
        "specificity_strict_ci": _ci(norm_tn, len(true_norm)),
        "sensitivity_scored": _rate(abn_tp, abn_tp + abn_fn_normal),
        "specificity_scored": _rate(norm_tn, norm_tn + norm_fp),
    }

    # Full confusion matrix: rows = true codes, columns = predicted codes + UNGRADABLE, ERROR, GATE.
    special_cols = (UNGRADABLE, ERROR, GATE)
    predicted_seen = {
        r.outcome for r in results if r.outcome not in special_cols
    }
    catalogue_index = {c: idx for idx, c in enumerate(EXTERNAL_EYE_CODES)}
    extra_pred = sorted(
        (c for c in predicted_seen if c not in eval_order),
        key=lambda c: (catalogue_index.get(c, 999), c),
    )
    cm_rows = eval_order + [OUT_OF_CATALOGUE]
    cm_cols = eval_order + extra_pred + list(special_cols)
    cm_counts = {row: {col: 0 for col in cm_cols} for row in cm_rows}
    for r in results:
        if r.true_code not in cm_counts:
            cm_rows.append(r.true_code)
            cm_counts[r.true_code] = {col: 0 for col in cm_cols}
        cm_counts[r.true_code][r.outcome] = cm_counts[r.true_code].get(r.outcome, 0) + 1

    # Out-of-catalogue summary (e.g. Uveitis), reported separately.
    ooc_counter = Counter(r.outcome for r in out_of_cat)
    ooc_outcomes = dict(sorted(ooc_counter.items(), key=lambda kv: (-kv[1], kv[0])))
    ooc_predicted = {k: v for k, v in ooc_outcomes.items() if k not in special_cols}

    answered = [r for r in results if r.called_claude and r.error is None]
    latencies = [r.latency_ms for r in results if r.latency_ms is not None]
    cost_total = (
        sum(r.input_tokens for r in results) * price_in / 1e6
        + sum(r.output_tokens for r in results) * price_out / 1e6
    )

    return {
        "n_images": n_images,
        "n_in_catalogue": len(in_catalogue),
        "n_out_of_catalogue": len(out_of_cat),
        "n_errors": n_errors,
        "errors": error_counts,
        "gate_stopped": gate_stopped,
        "gate_rate": _rate(gate_stopped, n_images),
        "ungradable_model": ungradable_model,
        "ungradable_model_rate": _rate(ungradable_model, n_images),
        "ungradable_total": ungradable_total,
        "ungradable_rate": _rate(ungradable_total, n_images),
        "per_class": per_class,
        "abnormal_vs_normal": abnormal_vs_normal,
        "confusion_matrix": {
            "rows": cm_rows,
            "columns": cm_cols,
            "counts": cm_counts,
        },
        "out_of_catalogue": {
            "n": len(out_of_cat),
            "outcomes": ooc_outcomes,
            "predicted_codes": ooc_predicted,
            "ungradable_model": ooc_counter.get(UNGRADABLE, 0),
            "gate": ooc_counter.get(GATE, 0),
            "error": ooc_counter.get(ERROR, 0),
        },
        "claude_calls": sum(1 for r in results if r.called_claude),
        "claude_answered": len(answered),
        "mean_latency_ms": float(np.mean(latencies)) if latencies else None,
        "latency_p50_ms": float(np.percentile(latencies, 50)) if latencies else None,
        "latency_p95_ms": float(np.percentile(latencies, 95)) if latencies else None,
        "mean_input_tokens": (
            sum(r.input_tokens for r in answered) / len(answered) if answered else None
        ),
        "mean_output_tokens": (
            sum(r.output_tokens for r in answered) / len(answered) if answered else None
        ),
        "cost_total_usd": cost_total,
        "cost_per_call_usd": cost_total / len(answered) if answered else None,
    }


# ---------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------


def _pct(value: float | None) -> str:
    return "—" if value is None else f"{value * 100:.1f}%"


def _pct_ci(ci: list[float] | None) -> str:
    return "—" if not ci else f"{ci[0] * 100:.1f}%–{ci[1] * 100:.1f}%"


def _fmt_num(value: float | None, fmt: str = ".1f", suffix: str = "") -> str:
    return "—" if value is None else f"{value:{fmt}}{suffix}"


def _markdown(summary: dict[str, Any], meta: dict[str, Any]) -> str:
    s = summary
    avn = s["abnormal_vs_normal"]
    cm = s["confusion_matrix"]
    ooc = s["out_of_catalogue"]

    lines = [
        f"# Claude external-eye eval — {meta.get('date', '')}, "
        f"{meta.get('model')}, {meta.get('prompt_version')}",
        "",
        f"Labels `{meta.get('labels')}` | analyzer `{meta.get('model_version')}`: "
        f"{s['n_images']} images ({s['n_in_catalogue']} in-catalogue, "
        f"{s['n_out_of_catalogue']} `out_of_catalogue`), "
        f"{s['claude_calls']} Claude calls ({s['claude_answered']} answered), "
        f"{s['gate_stopped']} stopped by quality gate, "
        f"{s['ungradable_model']} model `UNGRADABLE`, {s['n_errors']} errors.",
        "",
        "## Strict per-class metrics (in-catalogue only)",
        "",
        "Strict counting: a true-X image is correct only if prediction == X; "
        "`GATE`, `UNGRADABLE`, and `ERROR` all count as failures. "
        "`out_of_catalogue` (Uveitis) is excluded from catalogue recall and precision.",
        "",
        "| Class | Count (n) | Correct (TP) | Strict recall | Wilson 95% CI | Precision "
        "| Predicted | GATE | UNGRADABLE | ERROR |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|",
    ]
    for code, stats in s["per_class"].items():
        lines.append(
            f"| {display_code(code)} | {stats['n']} | {stats['tp']} "
            f"| {_pct(stats['recall'])} | {_pct_ci(stats['recall_ci'])} "
            f"| {_pct(stats['precision'])} | {stats['predicted']} "
            f"| {stats['gate']} | {stats['ungradable_model']} | {stats['error']} |"
        )

    lines += [
        "",
        "## Abnormal vs normal (in-catalogue only)",
        "",
        "Any gradable prediction other than `normal` (and not `UNGRADABLE`) counts as abnormal.",
        "",
        "| Metric | Value | Wilson 95% CI |",
        "|---|---|---|",
        f"| Strict abnormal sensitivity (`GATE`/`UNGRADABLE`/`ERROR` = miss) "
        f"| {_pct(avn['sensitivity_strict'])} ({avn['tp']}/{avn['n_abnormal']}) "
        f"| {_pct_ci(avn['sensitivity_strict_ci'])} |",
        f"| Strict normal specificity (`GATE`/`UNGRADABLE`/`ERROR` = not cleared) "
        f"| {_pct(avn['specificity_strict'])} ({avn['tn']}/{avn['n_normal']}) "
        f"| {_pct_ci(avn['specificity_strict_ci'])} |",
        f"| Scored-only abnormal sensitivity (excluding `GATE`/`UNGRADABLE`/`ERROR`) "
        f"| {_pct(avn['sensitivity_scored'])} ({avn['tp']}/{avn['tp'] + avn['fn_normal']}) | |",
        f"| Scored-only normal specificity (excluding `GATE`/`UNGRADABLE`/`ERROR`) "
        f"| {_pct(avn['specificity_scored'])} ({avn['tn']}/{avn['tn'] + avn['fp']}) | |",
        "",
        "## Ungradable rate, latency, tokens, and cost",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Total `UNGRADABLE` rate (`GATE` + model `UNGRADABLE`) "
        f"| {_pct(s['ungradable_rate'])} ({s['ungradable_total']}/{s['n_images']}) |",
        f"| Quality gate stopped (`GATE`) "
        f"| {_pct(s['gate_rate'])} ({s['gate_stopped']}/{s['n_images']}) |",
        f"| Model `UNGRADABLE` (`gradable=false` or `image_type=other`) "
        f"| {_pct(s['ungradable_model_rate'])} ({s['ungradable_model']}/{s['n_images']}) |",
        f"| Mean input / output tokens per answered call "
        f"| {_fmt_num(s['mean_input_tokens'], '.1f')} / {_fmt_num(s['mean_output_tokens'], '.1f')} |",
        f"| Latency mean / p50 / p95 "
        f"| {_fmt_num(s['mean_latency_ms'], '.0f', ' ms')} / "
        f"{_fmt_num(s['latency_p50_ms'], '.0f', ' ms')} / "
        f"{_fmt_num(s['latency_p95_ms'], '.0f', ' ms')} |",
        f"| Cost total / mean per answered call "
        f"| ${s['cost_total_usd']:.4f} / "
        + ("—" if s["cost_per_call_usd"] is None else f"${s['cost_per_call_usd']:.4f}")
        + " |",
        "",
        "## Confusion matrix (rows = true code, columns = outcome)",
        "",
    ]
    col_headers = [display_code(c) for c in cm["columns"]]
    lines.append("| True \\\\ Outcome | " + " | ".join(col_headers) + " |")
    lines.append("|---|" + "---:|" * len(cm["columns"]))
    for row in cm["rows"]:
        vals = [str(cm["counts"][row].get(col, 0)) for col in cm["columns"]]
        lines.append(f"| {display_code(row)} | " + " | ".join(vals) + " |")

    lines += [
        "",
        "## Out-of-catalogue predictions (`Uveitis` -> `out_of_catalogue`)",
        "",
        f"Reported separately; never counted as a miss. Total images: {ooc['n']}.",
        "",
    ]
    if ooc["outcomes"]:
        lines += ["| Outcome | Count |", "|---|---:|"]
        for outcome, count in ooc["outcomes"].items():
            lines.append(f"| {display_code(outcome)} | {count} |")
    else:
        lines.append("_No out-of-catalogue images in this run._")

    lines += [
        "",
        "## Limitations",
        "",
        "- **Web-search images, not phone captures:** the public datasets used so far (Mendeley "
        "`n9zp473wfw`, Kaggle cataract and conjunctivitis sets) are web search images, not "
        "photos taken with the app's phone camera.",
        "- **No per-image expert grades:** the Mendeley labels were checked by one professor; "
        "the Kaggle sets state no reviewer at all. Some labels are visibly wrong.",
        "- **Proxy label:** `ptosis (proxy)` maps from the Mendeley `Eyelid` (\"eyelid drooping\") "
        "folder, whose dataset description also includes swelling, irritation, and lumps.",
        "- **No patient IDs:** these datasets have no `patient_id`, so no patient-level split is "
        "possible.",
        "- **Single run, no repeat:** this is one run without repeated evaluation.",
        "- **Smoke test only:** this is a smoke test, not evidence of clinical accuracy.",
        "",
    ]
    return "\n".join(lines)


def write_report(
    summary: dict[str, Any],
    meta: dict[str, Any],
    results: list[ImageResult],
    out_dir: Path,
    today: date,
) -> tuple[Path, Path]:
    """Write ``<date>-<model>-external-eye.json`` and ``.md``; never overwrite."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{today.isoformat()}-{meta['model']}-external-eye"
    base, n = stem, 1
    while (out_dir / f"{base}.json").exists() or (out_dir / f"{base}.md").exists():
        n += 1
        base = f"{stem}-{n}"
    payload = {
        "meta": meta,
        "summary": summary,
        "images": [asdict(r) for r in results],
    }
    json_path = out_dir / f"{base}.json"
    md_path = out_dir / f"{base}.md"
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(_markdown(summary, {**meta, "date": today.isoformat()}), encoding="utf-8")
    return json_path, md_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument(
        "--labels",
        type=Path,
        required=True,
        help="CSV: image_path,true_code,proxy,source_class,sha256",
    )
    ap.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY)
    ap.add_argument(
        "--max-cost",
        type=float,
        default=DEFAULT_MAX_COST,
        help="USD; above it, refuse without --yes",
    )
    ap.add_argument("--yes", action="store_true", help="confirm a run above --max-cost")
    ap.add_argument("--limit", type=int, default=None, help="first N rows from --labels")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--price-in", type=float, default=None, help="USD per MTok input")
    ap.add_argument("--price-out", type=float, default=None, help="USD per MTok output")
    args = ap.parse_args(argv)
    if args.concurrency < 1:
        ap.error("--concurrency must be at least 1")
    if args.limit is not None and args.limit < 1:
        ap.error("--limit must be at least 1")
    return args


def _meta(
    args: argparse.Namespace,
    settings: Any,
    model_version: str,
    prompt_version: str,
    price_in: float,
    price_out: float,
    estimate: float,
    owned: bool,
) -> dict[str, Any]:
    return {
        "model": settings.claude_model,
        "prompt_version": prompt_version,
        "model_version": model_version,
        "labels": Path(args.labels).name,  # file name only, never its directory
        "limit": args.limit,
        "concurrency": args.concurrency,
        "quality_blur_min_var": settings.quality_blur_min_var,
        "claude_max_tokens": settings.claude_max_tokens,
        "claude_timeout_s": settings.claude_timeout_s,
        "client_max_retries": 0 if owned else None,  # None when a client was injected
        "price_in_per_mtok": price_in,
        "price_out_per_mtok": price_out,
        "estimate_usd": estimate,
    }


def main(argv: list[str] | None = None, *, client: Any = None) -> int:
    args = _parse_args(argv)

    # 1. labels and file existence
    try:
        rows = read_labels(args.labels)
    except (OSError, ValueError) as exc:
        print(f"labels: {exc}")
        return 2
    if args.limit is not None:
        rows = rows[: args.limit]
    if not rows:
        print("no labelled rows to evaluate")
        return 2
    missing = [r.image_path for r in rows if not r.image_path.is_file()]
    if missing:
        print(f"{len(missing)} image file(s) missing, e.g. {missing[0]}")
        return 2

    # 2. settings read identically to run_claude_eval.py (env / .env in cwd)
    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer
    from app.config import Settings

    overrides: dict[str, Any] = {"EYE_MODE": "demo", "EYE_MODEL_SOURCE": "claude"}
    try:
        settings = Settings(**overrides)
    except (ValueError, OSError) as exc:
        print(f"settings: {exc}")
        return 2
    model = settings.claude_model
    default_in, default_out = PRICES.get(model, (None, None))
    price_in = args.price_in if args.price_in is not None else default_in
    price_out = args.price_out if args.price_out is not None else default_out
    if price_in is None or price_out is None:
        print(f"no price for {model}; pass --price-in and --price-out (USD per MTok)")
        return 2

    # Read model_version/prompt_version directly from ClaudeExternalEyeAnalyzer without
    # constructing an HTTP client before the cost gate.
    probe_settings = settings.model_copy(update={"anthropic_api_key": None})
    model_version = ClaudeExternalEyeAnalyzer(probe_settings).model_version
    prompt_version = prompt_version_from_model_version(model_version)

    # 3. local pre-pass mirroring POST /api/v1/analyze before Claude
    n_calls = n_gated = n_bad = tokens = 0
    for row in rows:
        raw, error, ok = _read_and_check_local(row.image_path, settings)
        if error is not None:
            n_bad += 1
        elif not ok:
            n_gated += 1
        else:
            assert raw is not None
            n_calls += 1
            tokens += estimate_input_tokens(raw)
    estimate = upper_bound_cost(tokens, n_calls, settings.claude_max_tokens, price_in, price_out)

    n_ooc = sum(1 for r in rows if r.true_code == OUT_OF_CATALOGUE)
    print(f"Images: {len(rows) - n_ooc} in-catalogue, {n_ooc} out_of_catalogue ({len(rows)} total)")
    print(
        f"Local checks: {n_calls} reach Claude, {n_gated} stopped by the quality gate, "
        f"{n_bad} unreadable or too large"
    )
    print(
        f"Settings: model={model} prompt={prompt_version} model_version={model_version} "
        f"QUALITY_BLUR_MIN_VAR={settings.quality_blur_min_var} "
        f"CLAUDE_MAX_TOKENS={settings.claude_max_tokens} "
        f"CLAUDE_TIMEOUT_S={settings.claude_timeout_s} concurrency={args.concurrency}"
    )
    print(
        f"Cost estimate (upper bound, every answer at CLAUDE_MAX_TOKENS): "
        f"${estimate:.4f} for {n_calls} calls (max-cost=${args.max_cost:.2f})"
    )

    # 4. confirmation gate
    if estimate > args.max_cost and not args.yes:
        print(
            f"The estimate is above --max-cost ${args.max_cost:.2f}. Nothing was sent. "
            "Re-run with --yes to confirm, or use --limit for a pilot."
        )
        return 3

    # 5. production analyzer (one HTTP attempt, no retries)
    owned = client is None
    if owned:
        key = (settings.anthropic_api_key or "").strip()
        if not key:
            print("ANTHROPIC_API_KEY is not set (backend/.env or the shell)")
            return 2
        from app.inference import claude_http

        client = claude_http.ClaudeHTTPClient(api_key=key)
        analyzer = ClaudeExternalEyeAnalyzer(settings, client=client)
    else:
        # ClaudeExternalEyeAnalyzer.assess_with_usage checks model_loaded (bool(_key))
        # even when a fake client is injected. Supply a local non-secret placeholder
        # only for the injected-client instance, leaving env and .env untouched.
        analyzer_settings = (
            settings
            if (settings.anthropic_api_key or "").strip()
            else settings.model_copy(update={"anthropic_api_key": "injected-fake-client"})
        )
        analyzer = ClaudeExternalEyeAnalyzer(analyzer_settings, client=client)

    # 6. run, flushing partial results; summarize; write JSON + Markdown report
    today = date.today()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%H%M%S")
    partial = out_dir / f"{today.isoformat()}-{model}-external-eye-{stamp}.partial.jsonl"
    with partial.open("a", encoding="utf-8") as progress:

        def save(result: ImageResult) -> None:
            progress.write(json.dumps(asdict(result)) + "\n")
            progress.flush()

        async def run() -> list[ImageResult]:
            try:
                return await evaluate(rows, analyzer, settings, args.concurrency, on_result=save)
            finally:
                close = getattr(client, "close", None)
                if owned and close is not None:
                    await close()

        print(f"Saving results as they finish to {partial}")
        results = asyncio.run(run())
        summary = summarize(results, price_in, price_out)
        meta = _meta(
            args, settings, model_version, prompt_version, price_in, price_out, estimate, owned
        )
        json_path, md_path = write_report(summary, meta, results, out_dir, today)
    partial.unlink(missing_ok=True)
    print(f"Report: {json_path}\n        {md_path}")
    print(
        f"Done: {summary['claude_calls']} Claude calls, {summary['gate_stopped']} gated, "
        f"{summary['ungradable_model']} model UNGRADABLE, {summary['n_errors']} errors, "
        f"cost ${summary['cost_total_usd']:.4f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
