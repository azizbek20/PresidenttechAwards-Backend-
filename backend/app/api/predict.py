"""``POST /api/v1/predict`` — the whole screening flow (spec §5-C C4).

The step numbers in the code are the spec's step numbers; keeping them visible
is the cheapest way to prove at review time that no step was reordered. The
ordering carries real safety weight:

* the quality gate (step 5) runs on the FULL image and BEFORE the DR engine,
  so a blurry photo is UNGRADABLE without ``engine.predict`` ever being
  called (pinned by ``tests/contract/test_engine_spy.py``);
* the dedup lookup (step 3b) runs before inference, so a client retry of the
  same bytes replays the stored verdict instead of burning a second inference
  and creating a second exam (C14);
* persistence (step 10) is unconditional — a result the admin panel cannot
  corroborate never reaches the phone (C10).

Agent A (`preprocess`, `quality`) and Agent B (`db.base`, the
`crud` bodies) supply the modules imported below; this file only orchestrates
them against the frozen signatures.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import time
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, cast
from uuid import uuid4

from fastapi import APIRouter, File, Form, Request, UploadFile
from starlette.concurrency import run_in_threadpool

# Agent A delivers `preprocess`/`quality` and Agent B delivers
# `db.base` at the Phase 2 merge. They are imported as modules (not as loose
# functions) so tests can substitute them by dotted string, and aliased so the
# import form stays resolvable for the type checker on every branch.
import app.db.base as db_base
import app.inference.preprocess as preprocessing
import app.inference.quality as quality_gate
from app.api.deps import engine_for, fill_additive_keys, semaphore_for
from app.api.failed_uploads import record_failed_upload
from app.config import Settings, get_settings
from app.core import observability
from app.core.errors import ApiError
from app.db import crud
from app.inference.decision import DecisionResult, decide, decide_from_assessment
from app.inference.claude_log import log_claude_call, ms_since
from app.inference.engine import (
    ClaudePrediction,
    InferenceEngine,
    ModelUnavailable,
    Prediction,
)
from app.schemas import (
    DISCLAIMER,
    Decision,
    Eye,
    PredictResponse,
    Quality,
    TaskResponse,
    TaskStatusResponse,
)
import app.storage as storage

if TYPE_CHECKING:  # pragma: no cover - typing only
    from app.inference.claude_engine import ClaudeEngine

logger = logging.getLogger("eyedetect.predict")

router = APIRouter()

#: Upload is drained a megabyte at a time so the cap is enforced *while*
#: reading, never after buffering the whole body (C11).
READ_CHUNK = 1024 * 1024

_VALID_EYES: tuple[str | None, ...] = (None, "right", "left")

# --- C15: every one of these is shown verbatim to the user on the phone. ---
_D_EYE = "Ko'z noto'g'ri — 'right' yoki 'left' bo'lishi kerak"
_D_INVALID_IMAGE = "Rasm yaroqsiz yoki buzilgan — qayta suratga oling"
_D_INFERENCE = "Tahlil bajarilmadi — qayta urining"
_D_PERSISTENCE = "Natija saqlanmadi — qayta urining"
_D_MODEL = "Model tayyor emas — administratorga murojaat qiling"
_D_IDEMPOTENCY = "Bu kalit boshqa rasm uchun ishlatilgan"

#: Task ids of the form ``replay:<exam_id>`` point at an already stored exam.
_REPLAY_PREFIX = "replay:"


def _clean(value: str | None) -> str | None:
    """Blank form fields arrive as ``""``; treat them as absent."""
    if value is None:
        return None
    trimmed = value.strip()
    return trimmed or None


def _too_large_detail(settings: Settings) -> str:
    return f"Rasm hajmi juda katta — {settings.max_upload_mb} MB dan oshmasin"


def _utc_now() -> datetime:
    """Whole-second UTC: the wire format has no sub-second precision."""
    return datetime.now(timezone.utc).replace(microsecond=0)


def _wire_time(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


async def _read_capped(request: Request, file: UploadFile, cap: int) -> bytes:
    """Step 2: reject on Content-Length, then stream with a hard byte cap."""
    settings = get_settings()

    declared = request.headers.get("content-length")
    if declared is not None:
        try:
            if int(declared) > cap:
                raise ApiError(413, "payload_too_large", _too_large_detail(settings))
        except ValueError:
            # An unparsable Content-Length is not a reason to reject; the
            # chunked read below is the authoritative limit either way.
            logger.warning("ignoring unparsable Content-Length %r", declared)

    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await file.read(READ_CHUNK)
        if not chunk:
            break
        total += len(chunk)
        if total > cap:
            # Abort the moment the cap is crossed — never buffer-then-check.
            raise ApiError(413, "payload_too_large", _too_large_detail(settings))
        chunks.append(chunk)

    if total == 0:
        raise ApiError(400, "invalid_image", _D_INVALID_IMAGE)
    return b"".join(chunks)


def _lookup_replay(
    *,
    content_sha256: str,
    idempotency_key: str | None,
    patient_code: str | None,
    eye: str | None,
    window_min: int,
) -> tuple[str, dict[str, Any] | None]:
    """Step 3b (C14). Returns ``("replay", row)``, ``("conflict", None)`` or
    ``("miss", None)``.

    KNOWN DEMO LIMITATION, deliberately not hidden: this is a check-then-insert,
    so two *truly concurrent* uploads of identical bytes can both miss the
    lookup and both insert. The window is milliseconds wide and the real-world
    trigger (a phone retry after a timeout) is strictly sequential, so the
    pilot phase adds row locking / a unique constraint rather than this phase
    paying for it.
    """
    with db_base.get_session() as session:
        if idempotency_key:
            found = crud.find_by_idempotency_key(
                session, idempotency_key=idempotency_key, window_min=window_min
            )
            if found is None:
                return "miss", None
            stored_row, stored_sha = found
            if stored_sha != content_sha256:
                # Same key, different bytes: the client reused a key it must
                # not have. Answering 200 with the old result would show the
                # wrong eye's verdict for the new photo.
                return "conflict", None
            return "replay", dict(stored_row)

        prior = crud.find_recent_duplicate(
            session,
            content_sha256=content_sha256,
            patient_code=patient_code,
            eye=eye,
            window_min=window_min,
        )
        if prior is None:
            return "miss", None
        return "replay", dict(prior)


def _persist(
    *,
    exam_id: str,
    patient_code: str,
    eye: str | None,
    image_url: str,
    content_sha256: str,
    result: DecisionResult,
    blur_var: float | None,
    mean_gray: float | None,
    model_version: str,
    heatmap_url: str | None,
    processed_at: datetime,
    idempotency_key: str | None,
    assessment_json: str | None = None,
) -> None:
    """Step 10. One transaction, owned by Agent B's ``crud``.

    ``image_path``/``heatmap_path`` are stored as the PUBLIC ``/static/...``
    URLs, because ``crud.get_exam`` has to reconstruct ``image_url`` and
    ``heatmap_url`` for the wire and the filesystem location is derivable from
    the exam id anyway.
    """
    with db_base.get_session() as session:
        crud.create_exam_with_result(
            session,
            exam_id=exam_id,
            patient_code=patient_code,
            eye=eye,
            image_path=image_url,
            content_sha256=content_sha256,
            quality=result.quality,
            blur_var=blur_var,
            mean_gray=mean_gray,
            result=result,
            model_version=model_version,
            heatmap_path=heatmap_url,
            processed_at=processed_at,
            idempotency_key=idempotency_key,
            assessment_json=assessment_json,
        )


@router.post("/predict", response_model=PredictResponse)
async def predict(
    request: Request,
    file: UploadFile = File(...),  # noqa: B008 - FastAPI's declaration style
    patient_id: str | None = Form(default=None),
    eye: str | None = Form(default=None),
) -> PredictResponse:
    return await run_screening(request, file, patient_id, eye)


async def run_screening(
    request: Request,
    file: UploadFile,
    patient_id: str | None,
    eye: str | None,
) -> PredictResponse:
    """Steps 1-11, shared by ``/predict`` and ``/predict/async`` (plan §3.6).

    One code path means one set of errors: both endpoints raise the same
    ``ApiError`` at the same step, and neither can produce a verdict the other
    would not.
    """
    settings = get_settings()

    # ---- 1. eye validation ------------------------------------------------
    eye = _clean(eye)
    if eye not in _VALID_EYES:
        raise ApiError(422, "validation_error", _D_EYE)
    patient_id = _clean(patient_id)

    # ---- 2. capped streaming read ----------------------------------------
    raw = await _read_capped(request, file, settings.max_upload_bytes)

    # ---- 3. format sniff + decode ----------------------------------------
    if storage.sniff_ext(raw) is None:
        raise ApiError(400, "invalid_image", _D_INVALID_IMAGE)
    img = preprocessing.load_rgb(raw)
    if img is None:
        raise ApiError(400, "invalid_image", _D_INVALID_IMAGE)

    # ---- 3c. C9 gate: refuse before ANY state is read or written ---------
    # §4.9: "predict returns 503 model_unavailable — it never serves mock
    # output." This must sit ABOVE the replay in 3b, not merely outside the
    # `report.ok` branch below. A model-less shadow deployment sharing a
    # database with an earlier demo run would otherwise REPLAY a stored
    # mock-v0 exam: verified reachable end-to-end, returning
    # 200 {"model_version": "mock-v0", "mode": "shadow"} — precisely the
    # "answering as though a model were loaded" that C9 forbids. It is a
    # realistic configuration because the compose volume survives `down`,
    # EYE_MODE is a .env flip, and DEDUP_WINDOW_MIN reaches 1440 minutes.
    #
    # Placing it here (after decode, before dedup and before step 4's write)
    # also means a refused request stores no orphan original on disk.
    # A payload that is not an image at all still gets 400 from step 3: that
    # needs no model to reject and produces no verdict, so C9's harm cannot
    # occur.
    engine = engine_for(request.app)
    if not getattr(engine, "model_loaded", False):
        raise ApiError(503, "model_unavailable", _D_MODEL)

    # ---- 3b. dedup / idempotency (C14) -----------------------------------
    content_sha256 = hashlib.sha256(raw).hexdigest()
    idempotency_key = request.headers.get("Idempotency-Key")
    try:
        outcome, stored = await run_in_threadpool(
            _lookup_replay,
            content_sha256=content_sha256,
            idempotency_key=idempotency_key,
            patient_code=patient_id,
            eye=eye,
            window_min=settings.dedup_window_min,
        )
    except Exception as exc:
        # Without this, a DB outage here fell through to the catch-all
        # handler's "unhandled error on POST /api/v1/predict" — nothing in
        # that log line says which of predict's several DB/disk steps broke.
        # NOT `persistence_error`: that code specifically means "the result
        # you just submitted was not saved" (C10, step 10 below), and no exam
        # exists yet at this point — see
        # test_a_read_failure_does_not_masquerade_as_persistence_error.
        # No photo hash here: it links a log line to one exact photo.
        logger.exception("dedup lookup failed before exam creation")
        raise ApiError(500, "inference_error", _D_INFERENCE) from exc
    if outcome == "conflict":
        raise ApiError(409, "idempotency_conflict", _D_IDEMPOTENCY)
    if outcome == "replay" and stored is not None:
        logger.info("replaying exam %s for a duplicate upload", stored.get("exam_id"))
        replay = PredictResponse.model_validate(fill_additive_keys(stored, settings))
        observability.bind(exam_id=replay.exam_id, request_id=replay.request_id)
        return replay

    # ---- 4. identity + original bytes on disk ----------------------------
    exam_id = str(uuid4())
    observability.bind(exam_id=exam_id)
    try:
        _, image_url = await run_in_threadpool(storage.save_original, raw, exam_id)
    except Exception as exc:
        # Same reasoning as the dedup lookup above: a disk-full/permission
        # error here (no exam created yet) previously surfaced as the same
        # untraceable generic 500 as an actual model crash.
        logger.exception("failed to write the original image for exam %s", exam_id)
        raise ApiError(500, "inference_error", _D_INFERENCE) from exc

    try:
        # ---- 5. quality gate, on the FULL image, before any crop -------------
        report = await run_in_threadpool(quality_gate.assess, img, settings)

        # ---- 6. inference, only when the gate passed -------------------------
        # Two engine kinds (plan §3.6): a `wants_jpeg` engine (Claude) is awaited
        # with the uploaded bytes and nothing else — never patient_id or eye; the
        # mock still receives the normalised tensor.
        wants_jpeg = bool(getattr(engine, "wants_jpeg", False))
        pred: Prediction | None = None
        claude_pred: ClaudePrediction | None = None
        # The C9 gate ran at 3c, before dedup and before anything was written.
        if report.ok:
            try:
                if wants_jpeg:
                    claude = cast("ClaudeEngine", engine)
                    # `async with` (not acquire/release): a client that navigates
                    # away mid-request is cancelled here, and the permit must still
                    # come back or the server dies of slow permit exhaustion (C16).
                    async with semaphore_for(request.app):
                        started = time.perf_counter()
                        try:
                            claude_pred = await claude.assess(raw)
                        except (Exception, asyncio.CancelledError) as exc:
                            log_claude_call(
                                logger,
                                exc=exc,
                                task="fundus",
                                exam_id=exam_id,
                                model_version=claude.model_version,
                                latency_ms=ms_since(started),
                            )
                            raise
                else:
                    tensor = await run_in_threadpool(
                        _to_tensor, img, settings.engine_input_size
                    )
                    tensor_engine = cast(InferenceEngine, engine)
                    async with semaphore_for(request.app):
                        pred = await run_in_threadpool(tensor_engine.predict, tensor)
            except ModelUnavailable as exc:
                raise ApiError(503, "model_unavailable", _D_MODEL) from exc
            except ApiError:
                raise
            except Exception as exc:
                # No fallback verdict: an API error, timeout, refusal or invalid
                # model output is a 500 and nothing is persisted (CLAUDE.md).
                logger.exception("inference failed for exam %s", exam_id)
                raise ApiError(500, "inference_error", _D_INFERENCE) from exc

        # ---- 7. verdict (threshold lives server-side, only here) -------------
        if wants_jpeg:
            result = decide_from_assessment(
                claude_pred["assessment"] if claude_pred else None,
                report.ok,
                settings.referable_threshold,
                settings.uncertain_refers,
            )
        else:
            result = decide(pred, report.ok, settings.referable_threshold)

        # ---- 8. heatmap: removed in the Claude migration (plan §3.1) ----------
        heatmap_url: str | None = None

        # ---- 9. C2: the patient code is non-null from here on ----------------
        patient_code = patient_id or crud.generate_patient_code()

        # ---- 10. unconditional persistence (C10) -----------------------------
        processed_at = _utc_now()
        request_id = str(uuid4())
        observability.bind(request_id=request_id)
        if wants_jpeg:
            # The engine's version even when the gate stopped the call, so a
            # Claude deployment never records "mock-v0".
            model_version = str(getattr(engine, "model_version", settings.eye_model_version))
        else:
            model_version = pred["model_version"] if pred else settings.eye_model_version
        assessment_json = (
            claude_pred["assessment"].model_dump_json() if claude_pred else None
        )
        if claude_pred is not None:
            # One line per Claude call (backend/CLAUDE.md); failures are logged
            # where they happen, above. Never the image bytes, the key or the
            # patient id.
            log_claude_call(
                logger,
                task="fundus",
                request_id=request_id,
                exam_id=exam_id,
                model_version=claude_pred["model_version"],
                latency_ms=round(claude_pred["latency_ms"]),
                input_tokens=claude_pred["input_tokens"],
                output_tokens=claude_pred["output_tokens"],
                image_type=str(claude_pred["assessment"].image_type),
                decision=str(result.decision),
            )
    except Exception as exc:
        # Nothing is written before _persist, so record why this photo has no row.
        await record_failed_upload(
            exc,
            upload_id=exam_id,
            route="predict",
            analysis_type=None,
            image_path=image_url,
            content_sha256=content_sha256,
        )
        raise

    try:
        await run_in_threadpool(
            _persist,
            exam_id=exam_id,
            patient_code=patient_code,
            eye=eye,
            image_url=image_url,
            content_sha256=content_sha256,
            result=result,
            blur_var=report.blur_var,
            mean_gray=report.mean_gray,
            model_version=model_version,
            heatmap_url=heatmap_url,
            processed_at=processed_at,
            idempotency_key=idempotency_key,
            assessment_json=assessment_json,
        )
    except Exception as exc:  # C10 is unconditional: ANY failure is a 500.
        logger.exception("persistence failed for exam %s", exam_id)
        raise ApiError(500, "persistence_error", _D_PERSISTENCE) from exc

    # ---- 11. the frozen wire shape ---------------------------------------
    return wire_response(
        exam_id=exam_id,
        patient_code=patient_code,
        eye=eye,
        result=result,
        heatmap_url=heatmap_url,
        image_url=image_url,
        model_version=model_version,
        processed_at=processed_at,
        settings=settings,
        request_id=request_id,
    )


def wire_response(
    *,
    exam_id: str,
    patient_code: str,
    eye: str | None,
    result: DecisionResult,
    heatmap_url: str | None,
    image_url: str,
    model_version: str,
    processed_at: datetime,
    settings: Settings,
    request_id: str | None = None,
) -> PredictResponse:
    """Step 11 of :func:`run_screening`.

    ``request_id`` lets the sync path reuse the id it already logged.
    """
    return PredictResponse(
        exam_id=exam_id,
        patient_id=patient_code,
        eye=cast("Eye | None", eye),
        referable=result.referable,
        probability=result.probability,
        icdr_grade=result.icdr_grade,
        grade_label=result.grade_label,
        decision=cast("Decision", result.decision),
        decision_text=result.decision_text,
        quality=cast("Quality", result.quality),
        heatmap_url=heatmap_url,
        image_url=image_url,
        model_version=model_version,
        processed_at=_wire_time(processed_at),
        disclaimer=DISCLAIMER,
        request_id=request_id or str(uuid4()),
        mode=settings.eye_mode,
    )


@router.post("/predict/async", response_model=TaskResponse)
async def predict_async(
    request: Request,
    file: UploadFile = File(...),  # noqa: B008 - FastAPI's declaration style
    patient_id: str | None = Form(default=None),
    eye: str | None = Form(default=None),
) -> TaskResponse:
    """Run the screening inline; the phone then polls ``/predict/status/{id}``.

    Vercel runs no background worker (issue 2, plan §3.7), so the whole flow
    runs here through :func:`run_screening` — same steps, same errors, raised
    immediately as HTTP errors (the app shows ``detail``). The stored exam is
    then handed back as a ``replay:<exam_id>`` task. The first status MUST be
    ``PENDING`` or ``PROCESSING``: the app's polling loop throws on any other
    first status, so it is ``PROCESSING`` even though the result is ready.
    """
    response = await run_screening(request, file, patient_id, eye)
    return TaskResponse(
        task_id=f"{_REPLAY_PREFIX}{response.exam_id}",
        status="PROCESSING",
        message="Rasm tahlil qilindi, natija tayyorlanmoqda...",
    )


@router.get("/predict/status/{task_id}", response_model=TaskStatusResponse)
async def get_predict_status(task_id: str) -> TaskStatusResponse:
    settings = get_settings()

    if task_id.startswith(_REPLAY_PREFIX):
        exam_id = task_id[len(_REPLAY_PREFIX):]

        def _load() -> dict[str, Any] | None:
            with db_base.get_session() as session:
                exam = crud.get_exam(session, exam_id)
                return dict(exam) if exam else None

        exam = await run_in_threadpool(_load)
        if exam is None:
            return TaskStatusResponse(
                task_id=task_id, status="FAILURE", error="Natija topilmadi"
            )
        result = PredictResponse.model_validate(fill_additive_keys(exam, settings))
        return TaskStatusResponse(task_id=task_id, status="SUCCESS", result=result)

    # Every task id this server issues is a replay id; anything else (e.g. a
    # Celery id from an app session started before the migration) is unknown.
    return TaskStatusResponse(task_id=task_id, status="FAILURE", error="Natija topilmadi")


def _to_tensor(img: Any, size: int) -> Any:
    """Crop to the retina, then normalise to the engine's input tensor.

    Runs in the threadpool: both steps are OpenCV/NumPy work that would
    otherwise block the event loop for every concurrent request.
    """
    return preprocessing.to_model_input(preprocessing.retina_crop(img), size)
