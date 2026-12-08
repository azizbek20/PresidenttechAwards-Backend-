# BRB mini-app web frontend — design

Date: 2026-12-08. Builds on PR #37 (`/api/brb/login`, cookie auth, daily limit, `/api/brb/history`, owner-only dedup).

## Why

EYE DETECT is to be offered inside BRB Mobile, the bank's super-app, as a partner mini app in a WebView. That puts the app in front of the bank's users without an APK install. The native Android app stays as it is.

## Goals

- BRB Mobile opens `https://<backend>/miniapp/#web_session=...`. The user is signed in with no extra step.
- The user picks an analysis type, takes a photo with the camera and sees the result.
- The user sees their own past results.
- UI in Uzbek, Russian and English, chosen by the `language` the bank returns.

## Non-goals

- **Fundus / DR screening (`/predict`).** A plain phone camera cannot photograph the fundus; a result from such a photo would be wrong. Mini-app users get no DR screen.
- Payments (the Bucket invoice part of the bank docs).
- Any patient ID input. Results belong to the bank user's `sub`.
- Offline mode, PWA install, push notifications.

## Anti-goals

- A result shown without its disclaimer and recommendation.
- A demo (mock) analysis shown to a bank user as if it were real.
- The `#web_session` left in the address bar or in any log.

## Constraints

- Same origin as the API. The session cookie is `Secure`, `HttpOnly`, `SameSite=Lax`; a page on another domain would not send it.
- Vercel request bodies are capped at 4.5 MB; phone photos are often bigger. The page shrinks every photo before upload.
- The camera in a WebView needs the host app (BRB Mobile) to grant camera permission to the WebView. This is part of the bank letter.
- API errors carry one Uzbek `detail`. The page shows it as is, in every UI language.
- Daily limit `BRB_DAILY_LIMIT` (20) → `429 daily_limit_reached`.

## Approaches

| | What | Trade-off |
|---|---|---|
| **A (picked)** | Plain HTML, CSS and JS, no build, served by FastAPI at `/miniapp/` | No npm, no build step, Vercel deploy unchanged, light in the WebView. Harder to keep tidy past about ten screens. |
| B | Vite + Preact SPA, `dist` served by FastAPI | Nicer components, but adds an npm toolchain and a JS build step to a Python Vercel project and CI. |
| C | Separate Next.js project with rewrites to the API | Second deploy and a proxy, for a single-flow mini app. |

The user picked A on 2026-12-08.

## Decisions

- **Analysis types:** the page lists the types from `GET /api/v1/analysis/types` that have `model_ready: true`. Today that is external eye only; skin appears by itself once PR #36 (skin ONNX model) is merged. Oral and nail stay hidden while they are demo-only. If no type is ready, the page shows "Hozircha tahlil mavjud emas".
- **Files:** `backend/app/miniapp/` holds `index.html`, `app.js`, `style.css`, `i18n.js`. `app/main.py` mounts it with `StaticFiles(directory=..., html=True)` at `/miniapp`. It sits outside `/api/v1`, so `test_auth`'s rule that every `/api/v1` route needs the key still holds.
- **Login:**
  1. On load, read `location.hash`, then remove it right away with `history.replaceState`.
  2. With a `web_session`, call `POST /api/brb/login`; keep the returned `language`.
  3. Without one, call `GET /api/brb/history?limit=1`. A 200 means the cookie is still valid; a 401 shows "Mini-ilovani yopib, qayta oching".
- **Language:** `language` from login (`uz`, `ru` or `en`; anything else → `uz`), stored in `localStorage` so a reload keeps it.
- **Camera:**
  1. `navigator.permissions.query({name: "camera"})`, where supported.
  2. If permission is not `granted`, show a bottom sheet that explains why the camera is needed, with an "Allow" button. Only that button calls `getUserMedia({video: {facingMode: "environment"}})`, so the system prompt follows a user tap.
  3. If permission is denied or the API is missing, fall back to `<input type="file" accept="image/*" capture="environment">`.
- **Photo:** draw the frame (or the picked file) onto a canvas, scale the long side to at most 1568 px (the size the Claude engine uses), JPEG quality 0.85, then upload with `FormData` (`file`, `analysis_type`, plus `body_site` for types with `asks_body_site`).
- **Result screen:** risk-level colour, `top_label`, `recommendation`, the findings list, `disclaimer` always visible. When `is_demo` is true, show a "Demo natija" badge.
- **History screen:** `GET /api/brb/history`. Each row shows date, type label and risk colour; tapping a row opens the same result screen.
- **Errors:**
  - 401 → the reopen message;
  - 429 → the server's `detail`;
  - any other error → the server's `detail`, or a generic "Xatolik yuz berdi" if the body is not JSON.
- **Security headers on `/miniapp`:**
  - `Content-Security-Policy: default-src 'self'; img-src 'self' blob: data: https://*.public.blob.vercel-storage.com; connect-src 'self'; frame-ancestors 'none'`.
  - No inline scripts.

## Screens

```
[Tur tanlash]            [Kamera]               [Natija]              [Tarix]
 Ko'zning tashqi         +-------------+         ● Yuqori xavf         08.12  Ko'z  ●
  ko'rinishi  >          |   preview   |         Konyunktivit 72%      07.12  Teri  ●
 Teri         >          +-------------+         Tavsiya: ...          ...
                          (  Suratga olish )     Ogohlantirish: ...
 [Tarix]                                        [Yana tekshirish]
```

## Tests

Backend tests come first, in their own commit:
- `GET /miniapp/` returns HTML with the CSP header;
- `/miniapp/app.js` is served.

The page logic is checked by hand, first in a desktop browser against a local server, then in a phone WebView. There is no JS test runner in the repo, and adding one is out of scope.

For the desktop check, a session cookie is made by calling `sign_session()` with the local `EYE_SESSION_SECRET` and pasted into devtools. Chrome accepts `Secure` cookies on `http://localhost`. No dev-only login route ships.

## Left to the builder

- Exact copy for ru and en. Uzbek copy follows the existing app strings.
- Visual style: follow the Android app's colours (traffic-light risk colours).
- Whether the "Allow" sheet also links to system settings after a hard deny.

## Open, outside this work

- BRB Mobile must grant camera permission to the WebView: ask in the bank letter.
- Images are public Blob URLs (unguessable). The bank may require private storage.
- Vercel has no static outbound IP for the bank's allowlist.
