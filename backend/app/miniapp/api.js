import { t } from "./i18n.js";

// Same origin, so the HttpOnly eye_session cookie rides along by itself.
// Never throws: a network failure or a non-JSON body (a Vercel 413/504 page)
// becomes {ok: false, data: {detail: generic_error}}.
export async function call(method, path, body) {
  const init = { method, credentials: "same-origin" };
  if (body instanceof FormData) init.body = body;
  else if (body !== undefined) {
    init.body = JSON.stringify(body);
    init.headers = { "Content-Type": "application/json" };
  }
  let resp;
  try {
    resp = await fetch(path, init);
  } catch {
    return { ok: false, status: 0, data: { detail: t("generic_error") } };
  }
  let data = null;
  try {
    data = await resp.json();
  } catch {
    // not JSON
  }
  if (!resp.ok && (!data || typeof data.detail !== "string")) data = { detail: t("generic_error") };
  if (resp.status === 401) window.dispatchEvent(new Event("eye:reopen"));
  return { ok: resp.ok, status: resp.status, data: data ?? {} };
}
