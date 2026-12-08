# BRB mini-app web frontend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A no-build web page at `/miniapp/` that a BRB Mobile user opens in a WebView: auto-login, pick an analysis type, take a photo, see the result, see their history.

**Architecture:** Static files in `backend/app/miniapp/`, mounted by FastAPI with `StaticFiles(html=True)` at `/miniapp`, same origin as the API so the `eye_session` cookie just works. One small middleware adds a CSP header to `/miniapp` responses. The page is plain ES modules calling the existing endpoints from PR #37.

**Tech Stack:** FastAPI `StaticFiles`; HTML, CSS, vanilla JS (ES modules, `fetch`, `getUserMedia`, canvas). No npm.

**Spec:** `docs/superpowers/specs/2026-12-08-brb-miniapp-frontend-design.md`

## Global Constraints

- No build step, no npm, no inline `<script>` or inline event handlers (CSP has no `'unsafe-inline'` for scripts).
- CSP, exactly: `default-src 'self'; img-src 'self' blob: data: https://*.public.blob.vercel-storage.com; connect-src 'self'; frame-ancestors 'none'`.
- Photos: long side ≤ 1568 px, JPEG quality 0.85, before upload.
- Only types with `model_ready: true` are listed; `/predict` (fundus) is never called.
- `#web_session` is removed from the URL with `history.replaceState` before any request.
- Language: `uz`, `ru` or `en` from login; anything else → `uz`; kept in `localStorage["eye.lang"]`.
- API `detail` is shown verbatim (Uzbek) in every UI language.
- Backend: tests first in their own commit; implementation commits do not touch `tests/` (backend/CLAUDE.md).

## Review Focus

1. **Double tap on "Suratga olish"** — expect one upload; the button is disabled while a request runs.
2. **Network down / fetch throws** — expect the generic "Xatolik yuz berdi" text, and the button enabled again; never a blank screen.
3. **Bad or expired `web_session`** (login answers 401 or 422) — expect the reopen message, not a raw error.
4. **Camera denied or `getUserMedia` missing** (old WebView) — expect the file-input fallback to still produce a photo.
5. **Response not JSON** (Vercel 413/504 HTML page) — expect the generic error, no JS exception.

Items 1–5 are page logic with no JS test runner (spec: out of scope); each is a line in Task 4's manual checklist.

---

### Task 1: Serve `/miniapp/` with the CSP header

**Files:**
- Test: `backend/tests/contract/test_miniapp_static.py`
- Create: `backend/app/miniapp/index.html` (minimal shell for now)
- Modify: `backend/app/main.py` (mount + header middleware)

**Interfaces:**
- Produces: `MINIAPP_PREFIX = "/miniapp"` in `app/main.py`; `MINIAPP_CSP` string constant there.

- [ ] **Step 1: Write the failing tests** (use `build_client` from `tests/contract/_appkit.py`, no API key needed)

```python
CSP = ("default-src 'self'; img-src 'self' blob: data: "
       "https://*.public.blob.vercel-storage.com; connect-src 'self'; frame-ancestors 'none'")

def test_the_page_is_served_with_the_csp(app_client):
    resp = app_client.get("/miniapp/")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/html")
    assert resp.headers["content-security-policy"] == CSP

def test_the_script_is_served(app_client):
    resp = app_client.get("/miniapp/app.js")
    assert resp.status_code == 200
    assert "javascript" in resp.headers["content-type"]

def test_api_responses_get_no_page_csp(app_client):
    assert "content-security-policy" not in app_client.get("/health/live").headers
```

- [ ] **Step 2: Run, expect 404 failures**
  `cd backend && EYE_MODE=demo EYE_MODEL_DIR=C:/nonexistent-models venv/Scripts/python.exe -m pytest -q tests/contract/test_miniapp_static.py`

- [ ] **Step 3: Commit the tests alone** — `test(miniapp): /miniapp static page and CSP (failing)`

- [ ] **Step 4: Implement**
  - `index.html` + empty `app.js` (module).
  - In `create_app()`: `app.mount(MINIAPP_PREFIX, StaticFiles(directory=Path(__file__).parent / "miniapp", html=True), name="miniapp")`.
  - The CSP is set by a plain `@app.middleware("http")` that adds the header when `request.url.path.startswith(MINIAPP_PREFIX)`.

- [ ] **Step 5: Run the file, then the full gate** (`ruff check app tests`, `mypy app`, `pytest -m "not model and not perf"`); only the known Windows celery test may fail.

- [ ] **Step 6: Commit** — `feat(miniapp): serve /miniapp with a strict CSP`

### Task 2: Shell, i18n and login

**Files:**
- Modify: `backend/app/miniapp/index.html`
- Create: `backend/app/miniapp/style.css`, `backend/app/miniapp/i18n.js`, `backend/app/miniapp/api.js`
- Modify: `backend/app/miniapp/app.js`

**Interfaces:**
- `i18n.js`: `export function t(key)`, `export function setLang(code)` (normalises to uz/ru/en, stores `eye.lang`).
- `api.js`:
  - `export async function call(method, path, body?)` returns `{ok, status, data}`.
  - On non-JSON or a thrown fetch, `data = {detail: t("generic_error")}`.
  - A 401 from any call fires `window.dispatchEvent(new Event("eye:reopen"))`.
- `app.js`: `show(screenId)` toggles `<section id="...">`, which is one of `screen-loading`, `screen-types`, `screen-camera`, `screen-result`, `screen-history`, `screen-reopen`.

- [ ] **Step 1: Implement the login flow from the spec's "Login" decision**
  1. Read the hash, then `replaceState`.
  2. `POST /api/brb/login`, or else `GET /api/brb/history?limit=1`.
  3. On success go to `screen-types`; on 401/422 go to `screen-reopen`; on other errors show `detail`.
  The Uzbek keys come from the spec: `reopen` = "Mini-ilovani yopib, qayta oching", `generic_error` = "Xatolik yuz berdi", `no_types` = "Hozircha tahlil mavjud emas", `demo_badge` = "Demo natija".
- [ ] **Step 2: Manual check:**
  1. Run the server locally.
  2. Open `http://localhost:8000/miniapp/#web_session=abc`: the hash is gone and the reopen screen shows (no bank configured, so 503 → `detail` shown; with a bad hash → reopen).
  3. With a devtools cookie from `sign_session()`, the types screen shows.
- [ ] **Step 3: Commit** — `feat(miniapp): page shell, languages and login`

### Task 3: Types, camera, upload, result

**Files:**
- Create: `backend/app/miniapp/camera.js`
- Modify: `app.js`, `index.html`, `style.css`, `i18n.js`

**Interfaces:**
- `camera.js`:
  - `export async function cameraState()` returns `"granted" | "prompt" | "denied" | "unsupported"`.
  - `export async function startCamera(videoEl)` returns `MediaStream`.
  - `export async function toJpeg(source)` returns `Blob`; `source` is a `<video>` or a `File`. It scales the long side to ≤ 1568 and encodes at quality 0.85.

- [ ] **Step 1: Types screen.** `GET /api/v1/analysis/types`, keep `model_ready`, render buttons (label + description). If the list is empty, show `no_types`.
- [ ] **Step 2: Camera screen.**
  1. `cameraState()`. On `"prompt"`, open the bottom sheet; its "Allow" button calls `startCamera`.
  2. On `"denied"`/`"unsupported"` or a `startCamera` error, show the `<input type="file" accept="image/*" capture="environment">` fallback.
  3. A body-site `<select>` appears only when the type has `asks_body_site`.
- [ ] **Step 3: Upload.**
  1. Disable the shoot button.
  2. `toJpeg` → `FormData(file, analysis_type, body_site?)` → `POST /api/v1/analyze`.
  3. Re-enable the button in `finally`.
- [ ] **Step 4: Result screen.**
  - Show the risk colour (traffic-light classes per `risk_level`), `top_label`, `recommendation`, `findings`, and `disclaimer`, always visible.
  - When `is_demo` is true, add the `demo_badge`.
  - Also export `renderResult(analysis)` from `app.js`'s module scope for Task 4.
- [ ] **Step 5: Manual check:**
  1. With `EYE_MODE=demo EYE_MODEL_SOURCE=mock`, no type is ready, so the `no_types` empty state shows.
  2. With `EYE_MODEL_SOURCE=claude` and the key from `backend/.env`, external eye is listed. One real photo goes through to the result screen (one Claude call, about $0.015).
- [ ] **Step 6: Commit** — `feat(miniapp): pick a type, take a photo, show the result`

### Task 4: History, manual verification, PR

**Files:**
- Modify: `app.js`, `index.html`, `style.css`, `i18n.js`

- [ ] **Step 1: History screen.**
  - `GET /api/brb/history` → rows (local date, type label, risk colour). Tapping a row calls `renderResult(item.analysis)`.
  - Items with `predict` are not shown, since mini-app users never call it.
- [ ] **Step 2: Manual checklist** (desktop Chrome at phone size, then a phone browser over LAN):
  1. Login hash stripped.
  2. Reopen screen on 401/422.
  3. Double-tap sends one request (Network tab).
  4. Offline → generic error and the button comes back.
  5. Camera denied → file input works.
  6. A 413 HTML body → generic error.
  7. History opens a result.
  8. CSP violations: none in the console.
  9. `ru` and `en` switch with `localStorage["eye.lang"]`.
- [ ] **Step 3: Full gate** (ruff, mypy, pytest) and `graphify update .`.
- [ ] **Step 4: Commit** — `feat(miniapp): history screen`.
- [ ] **Step 5: Push and open a PR** with base `feat/brb-miniapp-login`, so the diff shows only the frontend. Its body lists the manual checklist results and the open bank items. Do not merge.
