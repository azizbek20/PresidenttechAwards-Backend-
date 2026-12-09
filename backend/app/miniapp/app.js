import { apply, locale, setLang, t } from "./i18n.js";
import { call } from "./api.js";
import { cameraState, hasTwoCameras, startCamera, stopCamera, toJpeg } from "./camera.js";

const $ = (id) => document.getElementById(id);
const SCREENS = ["loading", "error", "reopen", "types", "camera", "result", "history"];
const BACK_TO = { camera: "types", result: "types", history: "types" };
let current = "loading";
let retry = null;
let stream = null;
let type = null;
let busy = false;
let facing = "environment";

function el(tag, props = {}, text) {
  const node = Object.assign(document.createElement(tag), props);
  if (text != null) node.textContent = text;
  return node;
}

function show(name) {
  if (name !== "camera") {
    stopCamera(stream);
    stream = null;
    $("sheet").hidden = true;
  }
  for (const s of SCREENS) $(`screen-${s}`).hidden = s !== name;
  current = name;
  $("back").hidden = !(name in BACK_TO);
  $("to-history").hidden = name !== "types";
  window.scrollTo(0, 0);
}

function fail(detail, again) {
  if (current === "reopen") return; // a 401 already said what to do
  $("error-text").textContent = detail;
  retry = again;
  show("error");
}

// BRB Mobile opens the page with #web_session=<id>; a bare #<id> is accepted too.
function takeWebSession() {
  const hash = location.hash.slice(1);
  if (!hash) return null;
  history.replaceState(null, "", location.pathname + location.search);
  return new URLSearchParams(hash).get("web_session") ?? (hash.includes("=") ? null : hash);
}

async function start() {
  show("loading");
  const webSession = takeWebSession();
  const r = webSession
    ? await call("POST", "/api/brb/login", { web_session: webSession })
    : await call("GET", "/api/brb/history?limit=1");
  if (r.status === 401 || r.status === 422) return show("reopen");
  if (!r.ok) return fail(r.data.detail, start);
  if (webSession) setLang(r.data.language);
  loadTypes();
}

async function loadTypes() {
  show("loading");
  const r = await call("GET", "/api/v1/analysis/types");
  if (!r.ok) return fail(r.data.detail, loadTypes);
  const ready = (Array.isArray(r.data) ? r.data : []).filter((x) => x.model_ready);
  $("types").replaceChildren(
    ...ready.map((item) => {
      const button = el("button", { type: "button" });
      const text = el("span");
      text.append(el("span", { className: "title" }, item.label));
      text.append(el("span", { className: "sub" }, item.description));
      button.append(text);
      button.addEventListener("click", () => openCamera(item));
      const li = el("li");
      li.append(button);
      return li;
    }),
  );
  $("no-types").hidden = ready.length > 0;
  show("types");
}

// ---- camera ---------------------------------------------------------------
async function openCamera(item) {
  type = item;
  $("camera-type").textContent = item.label;
  $("body-site-wrap").hidden = !item.asks_body_site;
  $("body-site").value = "";
  $("camera-error").hidden = true;
  setLive(false);
  show("camera");
  const state = await cameraState();
  if (current !== "camera") return;
  if (state === "granted") openStream();
  else if (state === "prompt") $("sheet").hidden = false;
  // denied / unsupported: the file input stays
}

// Live preview + shutter, or the file input as the fallback.
function setLive(live) {
  $("video").hidden = !live;
  $("shoot").hidden = !live;
  $("file-wrap").hidden = live;
  if (!live) $("flip").hidden = true;
}

async function openStream() {
  $("sheet").hidden = true;
  try {
    const opened = await startCamera($("video"), facing);
    if (current !== "camera") return stopCamera(opened); // the user left meanwhile
    stream = opened;
    $("video").classList.toggle("front", facing === "user");
    setLive(true);
    $("flip").hidden = !(await hasTwoCameras()); // labels/devices are known only after a grant
    return true;
  } catch {
    setLive(false); // denied or no camera: the file input still works
    return false;
  }
}

async function flipCamera() {
  if (busy) return;
  const previous = facing;
  facing = facing === "environment" ? "user" : "environment";
  stopCamera(stream);
  stream = null;
  if (!(await openStream())) {
    facing = previous; // that side would not open: go back to the one that worked
    await openStream();
  }
}

function setBusy(on) {
  busy = on;
  $("shoot").disabled = on;
  $("flip").disabled = on;
  $("file").disabled = on;
  $("shoot").textContent = t(on ? "sending" : "shoot");
  $("file-text").textContent = t(on ? "sending" : "pick_photo");
}

function cameraError(detail) {
  $("camera-error").textContent = detail;
  $("camera-error").hidden = false;
}

async function upload(makeJpeg) {
  if (busy) return; // a double tap sends one request
  setBusy(true);
  $("camera-error").hidden = true;
  try {
    let jpeg;
    try {
      jpeg = await makeJpeg();
    } catch {
      return cameraError(t("generic_error")); // unreadable file or no frame yet
    }
    const form = new FormData();
    form.append("file", jpeg, "photo.jpg");
    form.append("analysis_type", type.code);
    const site = $("body-site").value.trim();
    if (type.asks_body_site && site) form.append("body_site", site);
    const r = await call("POST", "/api/v1/analyze", form);
    if (r.ok) renderResult(r.data);
    else if (r.status !== 401) cameraError(r.data.detail);
  } finally {
    setBusy(false);
    $("file").value = "";
  }
}

// ---- history --------------------------------------------------------------
async function loadHistory() {
  show("loading");
  const r = await call("GET", "/api/brb/history");
  if (!r.ok) return fail(r.data.detail, loadHistory);
  // The mini app only calls /analyze, so "predict" items are not shown.
  const items = (Array.isArray(r.data.items) ? r.data.items : []).filter((i) => i.analysis);
  $("history").replaceChildren(
    ...items.map(({ analysis, created_at }) => {
      const button = el("button", { type: "button" });
      button.append(el("span", { className: `dot risk-${analysis.risk_level}`, ariaHidden: "true" }));
      const text = el("span");
      text.append(el("span", { className: "title" }, analysis.analysis_label));
      text.append(el("span", { className: "sub" }, formatDate(created_at)));
      button.append(text);
      button.addEventListener("click", () => renderResult(analysis, "history"));
      const li = el("li");
      li.append(button);
      return li;
    }),
  );
  $("history-empty").hidden = items.length > 0;
  show("history");
}

function formatDate(iso) {
  const date = new Date(iso);
  return Number.isNaN(date.getTime())
    ? ""
    : // Numeric: Chrome's "uz" medium date reads "2026 M12 8".
      date.toLocaleString(locale(), {
        day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit",
      });
}

// ---- result ---------------------------------------------------------------
export function renderResult(a, from = "types") {
  BACK_TO.result = from;
  const level = ["low", "medium", "high"].includes(a.risk_level) ? a.risk_level : "ungradable";
  $("risk").className = `risk risk-${level}`;
  $("risk").textContent =
    level === "ungradable" || !a.top_label ? t(`risk_${level}`) : `${t(`risk_${level}`)} — ${a.top_label}`;
  $("demo").hidden = !a.is_demo;
  $("result-img").hidden = !a.image_url;
  if (a.image_url) $("result-img").src = a.image_url;
  $("recommendation").textContent = a.recommendation || "";
  const findings = Array.isArray(a.findings) ? a.findings : [];
  $("findings").replaceChildren(
    ...findings.map((f) =>
      el("li", { className: `risk-${f.risk}` }, `${f.label} — ${Math.round(f.probability * 100)}%`),
    ),
  );
  $("findings-wrap").hidden = findings.length === 0;
  $("disclaimer").textContent = a.disclaimer || "";
  show("result");
}

// ---- wiring ---------------------------------------------------------------
window.addEventListener("eye:reopen", () => show("reopen"));
$("error-retry").addEventListener("click", () => retry?.());
$("back").addEventListener("click", () => (BACK_TO[current] === "types" ? loadTypes() : loadHistory()));
$("to-history").addEventListener("click", loadHistory);
$("allow").addEventListener("click", openStream);
$("not-now").addEventListener("click", () => ($("sheet").hidden = true));
$("shoot").addEventListener("click", () => upload(() => toJpeg($("video"))));
$("flip").addEventListener("click", flipCamera);
$("file").addEventListener("change", () => {
  const file = $("file").files[0];
  if (file) upload(() => toJpeg(file));
});
$("again").addEventListener("click", () => (type ? openCamera(type) : loadTypes()));
apply();
start();
