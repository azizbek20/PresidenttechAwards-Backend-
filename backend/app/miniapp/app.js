import { apply, setLang, t } from "./i18n.js";
import { call } from "./api.js";

const $ = (id) => document.getElementById(id);
const SCREENS = ["loading", "error", "reopen", "types"];
let current = "loading";
let retry = null;

function el(tag, props = {}, text) {
  const node = Object.assign(document.createElement(tag), props);
  if (text != null) node.textContent = text;
  return node;
}

function show(name) {
  for (const s of SCREENS) $(`screen-${s}`).hidden = s !== name;
  current = name;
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
    ...ready.map((type) => {
      const button = el("button", { type: "button" });
      const text = el("span");
      text.append(el("span", { className: "title" }, type.label));
      text.append(el("span", { className: "sub" }, type.description));
      button.append(text);
      const li = el("li");
      li.append(button);
      return li;
    }),
  );
  $("no-types").hidden = ready.length > 0;
  show("types");
}

window.addEventListener("eye:reopen", () => show("reopen"));
$("error-retry").addEventListener("click", () => retry?.());
apply();
start();
