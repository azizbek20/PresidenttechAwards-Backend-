"""Claude vision adapter for external-eye screening.

This is a shadow/decision-support adapter, not a clinical diagnosis.  The
output is strictly validated and no patient metadata is sent to Claude.
"""

from __future__ import annotations

import asyncio
import base64
import json
import math
from typing import Any, Literal, get_args

from pydantic import BaseModel, Field

from app.inference.claude_engine import prepare_jpeg
from app.inference.claude_http import ClaudeHTTPClient

ExternalEyeCode = Literal[
    "normal",
    "conjunctivitis",
    "blepharitis",
    "scleral_icterus",
    "eyelid_disorder",
    "chalazion",
    "hordeolum",
    "entropion",
    "ectropion",
    "cataract",
    "pterygium",
    "pinguecula",
    "subconjunctival_hemorrhage",
    "corneal_opacity",
    "microphthalmia",
    "glaucoma_signs",
    "coloboma",
    "ptosis",
    "anisocoria",
    "strabismus",
    "nystagmus",
]
EXTERNAL_EYE_CODES = get_args(ExternalEyeCode)

Presence = Literal["present", "absent", "uncertain"]


class ExternalEyeFinding(BaseModel):
    code: ExternalEyeCode
    probability: float = Field(ge=0.0, le=1.0)
    risk: Literal["low", "medium", "high"]


class ExternalEyeAssessment(BaseModel):
    image_type: Literal["external_eye", "other"]
    gradable: bool
    quality_issues: list[Literal["blur", "too_dark", "overexposed", "small_field", "obstruction"]]
    top_finding: ExternalEyeCode
    probability: float = Field(ge=0.0, le=1.0)
    findings: list[ExternalEyeFinding]
    rationale: str


class ClaudeExternalEyeOutputError(RuntimeError):
    """Like ``ClaudeOutputError``: ``outcome`` is logged, the message is not."""

    def __init__(self, message: str, *, outcome: str = "invalid_output") -> None:
        super().__init__(message)
        self.outcome = outcome


def _usable(image_type: str, gradable: bool) -> bool:
    """A gradable external-eye answer: the only kind whose findings are checked and used."""
    return gradable and image_type == "external_eye"


def external_eye_probs(assessment: dict[str, Any], atype: Any) -> list[float] | None:
    """Claude's per-code probabilities in catalogue order, or None if not gradable.

    Claude's own per-finding ``risk`` is ignored: the verdict is computed on the
    server from the catalogue, exactly like the ONNX analyzers.
    """
    if not _usable(assessment["image_type"], assessment["gradable"]):
        return None
    by_code = {item["code"]: float(item["probability"]) for item in assessment["findings"]}
    return [by_code[c.code] for c in atype.conditions]


def _close_schema(node: Any, defs: dict[str, Any]) -> Any:
    if isinstance(node, list):
        return [_close_schema(item, defs) for item in node]
    if not isinstance(node, dict):
        return node
    if "$ref" in node:
        name = node["$ref"].rsplit("/", 1)[-1]
        return _close_schema(defs[name], defs)
    unsupported = {
        "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum",
        "multipleOf", "minLength", "maxLength", "pattern", "title",
        "default", "minItems", "maxItems",
    }
    out = {
        key: _close_schema(value, defs)
        for key, value in node.items()
        if key not in unsupported and key != "$defs"
    }
    if out.get("type") == "object" and "properties" in out:
        out["additionalProperties"] = False
        out["required"] = list(out["properties"])
    return out


def external_eye_json_schema() -> dict[str, Any]:
    raw = ExternalEyeAssessment.model_json_schema()
    return _close_schema(raw, raw.get("$defs", {}))


SYSTEM_PROMPT = """You assess an ordinary camera photograph of an external eye for
screening and referral support only. You are not a diagnostic authority.

Return one of these exact finding codes:
normal, conjunctivitis, blepharitis, scleral_icterus, eyelid_disorder,
chalazion, hordeolum, entropion, ectropion, cataract, pterygium, pinguecula,
subconjunctival_hemorrhage, corneal_opacity, microphthalmia, glaucoma_signs,
coloboma, ptosis, anisocoria, strabismus, nystagmus.

Rules:
- If the image is not an external-eye photograph or is too poor to assess,
  set image_type=other or gradable=false and list the quality issues.
- Never state a confirmed diagnosis. Output a visible-sign probability.
- For eyelid, conjunctival, corneal, pupil, cataract, growth, alignment,
  size and redness findings, use only visible evidence.
- Do not infer glaucoma or another disease solely from eye redness.
- Include all 21 findings sorted by probability from highest to lowest.
- Probabilities must sum to 1.0 for a gradable image.
- Use no patient ID or metadata in your answer.
"""

SYSTEM_PROMPT_V2 = """You assess ordinary camera photographs of the external eye for
screening and referral support only. You are not a diagnostic authority.

You get one photo (a close-up of one eye) or two photos: image 1 is the
close-up, image 2 shows both eyes of the same person.

Return one of these exact finding codes:
normal, conjunctivitis, blepharitis, scleral_icterus, eyelid_disorder,
chalazion, hordeolum, entropion, ectropion, cataract, pterygium, pinguecula,
subconjunctival_hemorrhage, corneal_opacity, microphthalmia, glaucoma_signs,
coloboma, ptosis, anisocoria, strabismus, nystagmus.

Visible signs for each code:
- conjunctivitis: diffuse redness of the white of the eye or the inner lids,
  with discharge or a watery shine.
- subconjunctival_hemorrhage: a flat, sharp-edged, bright red patch on the
  white of the eye.
- blepharitis: red, thickened or crusted lid margins; scales at the lash base.
- chalazion: a round, firm-looking lump inside the lid, away from the margin.
- hordeolum: a red, swollen bump at the lid margin, often with a yellow head.
- eyelid_disorder: other lid swelling, lesion or inflammation that no more
  specific code describes.
- entropion: lid margin turned inward, lashes touching the eye.
- ectropion: lower lid sagging or turned outward, inner lid exposed.
- ptosis: an upper lid covering much more of the iris than normal, or, with
  both eyes in view, one upper lid clearly lower than the other.
- pterygium: a triangular, fleshy growth with vessels, from the white of the
  eye onto the cornea.
- pinguecula: a yellow-white raised spot on the white beside the cornea that
  does not cross onto it.
- cataract: a white, grey or yellow-brown haze inside the pupil, behind a
  clear cornea.
- corneal_opacity: a white or grey spot or scar on the cornea itself.
- coloboma: a keyhole- or notch-shaped pupil, or a gap in the iris or lid.
- anisocoria: pupils of clearly different size.
- strabismus: the eyes point in different directions; the light reflexes sit
  at different places in the two pupils.
- microphthalmia: one eye clearly smaller than the other (eye opening and
  cornea).
- scleral_icterus: yellow white of the eye in good light.
- glaucoma_signs: a hazy cornea with a mid-dilated pupil; never redness alone.
- nystagmus: not visible in a still photo; keep it near zero.
- normal: none of the signs above.

Rules:
- If no photo shows an external eye, or the close-up is too poor to assess,
  set image_type=other or gradable=false and list the quality issues.
- Both eyes rule: strabismus, anisocoria and microphthalmia compare the two
  eyes. Judge them only when a photo shows both eyes; otherwise keep them low
  and do not guess from one eye.
- Use the close-up for lid, conjunctiva, cornea, lens and growth findings,
  and the both-eyes photo for alignment, symmetry, lid height and size.
- Never state a confirmed diagnosis. Output a visible-sign probability.
- Include all 21 findings sorted by probability from highest to lowest.
- Probabilities must sum to 1.0 for a gradable image.
- Describe eyes only, never a person's identity. Use no patient ID or metadata.
"""

_SYSTEM_PROMPTS = {"v1": SYSTEM_PROMPT, "v2": SYSTEM_PROMPT_V2}

USER_INSTRUCTION = (
    "Assess this external-eye photograph for screening. "
    "Fill every required field of the JSON schema."
)
CLOSE_UP_LABEL = "Image 1: close-up of one eye."
BOTH_EYES_LABEL = "Image 2: both eyes of the same person, for alignment, symmetry and size."


def _image_block(prepared: bytes) -> dict[str, Any]:
    return {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": "image/jpeg",
            "data": base64.standard_b64encode(prepared).decode("ascii"),
        },
    }


class ClaudeExternalEyeAnalyzer:
    wants_jpeg = True

    def __init__(self, settings: Any, client: Any = None) -> None:
        key = getattr(settings.anthropic_api_key, "get_secret_value", lambda: settings.anthropic_api_key)()
        self._key = str(key or "")
        self._settings = settings
        self._owns_client = client is None
        self._client = client or (
            ClaudeHTTPClient(api_key=self._key) if self.model_loaded else None
        )
        self._schema = external_eye_json_schema()

    @property
    def model_loaded(self) -> bool:
        return bool(self._key)

    @property
    def model_version(self) -> str:
        return f"{self._settings.claude_model}/external-eye-prompt-{self._settings.external_eye_prompt_version}"

    async def close(self) -> None:
        if self._owns_client and self._client is not None:
            await self._client.close()

    async def assess(self, raw_jpeg: bytes) -> dict[str, Any]:
        assessment, _ = await self.assess_with_usage(raw_jpeg)
        return assessment

    async def assess_with_usage(
        self, raw_jpeg: bytes, both_eyes_jpeg: bytes | None = None
    ) -> tuple[dict[str, Any], dict[str, int]]:
        """The assessment, and ``input_tokens`` / ``output_tokens`` for the log.

        ``both_eyes_jpeg`` is the optional second photo; it goes second, and each
        photo is labelled so the prompt's both-eyes rule can refer to it.
        """
        if not self.model_loaded or self._client is None:
            raise ClaudeExternalEyeOutputError(
                "ANTHROPIC_API_KEY is not configured", outcome="not_configured"
            )

        close_up = _image_block(await asyncio.to_thread(prepare_jpeg, raw_jpeg))
        instruction = {"type": "text", "text": USER_INSTRUCTION}
        if both_eyes_jpeg is None:
            content = [close_up, instruction]
        else:
            both_eyes = _image_block(await asyncio.to_thread(prepare_jpeg, both_eyes_jpeg))
            content = [
                {"type": "text", "text": CLOSE_UP_LABEL},
                close_up,
                {"type": "text", "text": BOTH_EYES_LABEL},
                both_eyes,
                instruction,
            ]
        body = {
            "model": self._settings.claude_model,
            "max_tokens": self._settings.claude_max_tokens,
            "system": _SYSTEM_PROMPTS[self._settings.external_eye_prompt_version],
            "messages": [{"role": "user", "content": content}],
            "output_config": {"format": {"type": "json_schema", "schema": self._schema}},
        }
        response = await self._client.create_message(
            body, timeout=self._settings.claude_timeout_s
        )
        stop_reason = response.get("stop_reason")
        if stop_reason in ("refusal", "max_tokens"):
            raise ClaudeExternalEyeOutputError(
                f"unusable answer: stop_reason={stop_reason}", outcome=str(stop_reason)
            )
        text = next(
            (
                block.get("text")
                for block in response.get("content") or []
                if isinstance(block, dict) and block.get("type") == "text"
            ),
            None,
        )
        if not text:
            raise ClaudeExternalEyeOutputError("no structured output in the response")
        try:
            parsed = json.loads(text)
        except ValueError as exc:
            raise ClaudeExternalEyeOutputError("structured output is not valid JSON") from exc

        assessment = ExternalEyeAssessment.model_validate(parsed)
        if not math.isfinite(assessment.probability):
            raise ClaudeExternalEyeOutputError("probability is not finite")
        # Any other answer is a retake, so its findings must not turn it into a 500
        # (a fundus photo sent as external_eye, 2026-12-09).
        if _usable(assessment.image_type, assessment.gradable):
            codes = [item.code for item in assessment.findings]
            if len(codes) != len(EXTERNAL_EYE_CODES) or set(codes) != set(EXTERNAL_EYE_CODES):
                raise ClaudeExternalEyeOutputError("findings must contain each supported code exactly once")
            total = sum(item.probability for item in assessment.findings)
            # Claude's 21 rounded values sum to 0.98-1.02 (eval 2026-12-08): renormalise those.
            if abs(total - 1.0) > 0.05:
                raise ClaudeExternalEyeOutputError("finding probabilities do not sum to 1.0")
            by_code = {item.code: item.probability for item in assessment.findings}
            top = max(by_code.values())
            if by_code[assessment.top_finding] < top:  # a tie with another code is fine
                raise ClaudeExternalEyeOutputError("top_finding does not match the highest probability")
            if abs(top - assessment.probability) > 0.01:
                raise ClaudeExternalEyeOutputError("probability does not match top_finding")
            for item in assessment.findings:
                item.probability /= total
            assessment.probability = top / total
        usage = response.get("usage") or {}
        tokens = {
            "input_tokens": sum(
                int(usage.get(k) or 0)
                for k in (
                    "input_tokens",
                    "cache_read_input_tokens",
                    "cache_creation_input_tokens",
                )
            ),
            "output_tokens": int(usage.get("output_tokens") or 0),
        }
        return assessment.model_dump(mode="python"), tokens
