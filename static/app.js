"use strict";
const $ = (id) => document.getElementById(id);

const state = { lang: "en", catalogue: [], appliance: null, type: null, photo: null, lastRaw: null };

const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const tx = (key, vars = {}) => (UI[state.lang][key] ?? UI.en[key] ?? key).replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? "");
const tips = (list) => (list && list.length ? `<ul class="tips">${list.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>` : "");
const notes = (list, cls = "") => (list || []).map((n) => `<p class="note ${cls}">${esc(n)}</p>`).join("");
const after = (html) => (html ? `<div class="after">${html}</div>` : "");
const facts = (rows) => `<dl>${rows.filter((r) => r[1]).map(([k, v]) => `<dt>${esc(tx(k))}</dt><dd>${esc(v)}</dd>`).join("")}</dl>`;

/* =================== language =================== */
function storedLang() {
  try { return localStorage.getItem("lang"); } catch { return null; }
}
function initialLang() {
  const saved = storedLang();
  if (saved && UI[saved]) return saved;
  const guess = (navigator.language || "en").slice(0, 2);
  return UI[guess] ? guess : "en";
}

function applyStaticText() {
  document.documentElement.lang = state.lang;
  document.documentElement.dir = DIRS[state.lang];
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = tx(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => { el.setAttribute("aria-label", tx(el.dataset.i18nAria)); });
  document.querySelectorAll(".langs button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === state.lang)));
  if (!$("go").disabled) $("goText").textContent = tx("analyze");
  document.title = tx("title");
}

async function setLang(lang) {
  state.lang = lang;
  try { localStorage.setItem("lang", lang); } catch { /* storage may be unavailable */ }
  applyStaticText();
  await loadCatalogue();
  if (state.lastRaw) showResult(state.lastRaw);
}
document.querySelector(".langs").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-lang]"); if (b) setLang(b.dataset.lang);
});

/* =================== appliance / type / fields =================== */
function currentFieldValues() {
  const v = {};
  document.querySelectorAll("[data-field]").forEach((el) => { v[el.dataset.field] = el.value; });
  return v;
}

function renderAppliances() {
  $("appliances").innerHTML = state.catalogue.map((a) =>
    `<button type="button" class="tile" role="radio" data-id="${esc(a.id)}" aria-checked="${a.id === state.appliance}" style="--w:${DRAWINGS[a.id]?.w || 90}">
       ${DRAWINGS[a.id]?.svg || ""}<span class="label"><span>${esc(a.name)}</span></span></button>`).join("");
}

function renderTypes() {
  const a = state.catalogue.find((x) => x.id === state.appliance);
  $("types").innerHTML = a.types.map((t) =>
    `<button type="button" class="type" role="radio" data-id="${esc(t.id)}" aria-checked="${t.id === state.type}">${esc(t.label)}</button>`).join("");
}

function renderFields(keep = {}) {
  const a = state.catalogue.find((x) => x.id === state.appliance);
  $("fields").innerHTML = (a.fields || []).map((f) => {
    const label = `<label class="field-label" for="f_${esc(f.name)}">${esc(f.label)}</label>`;
    if (f.type === "text") return `${label}<input type="text" id="f_${esc(f.name)}" data-field="${esc(f.name)}" maxlength="500" autocomplete="off">`;
    return `${label}<select id="f_${esc(f.name)}" data-field="${esc(f.name)}">` +
      f.options.map((o) => `<option value="${esc(o[0])}">${esc(o[1])}</option>`).join("") + `</select>`;
  }).join("");
  Object.entries(keep).forEach(([name, value]) => {
    const el = document.querySelector(`[data-field="${name}"]`); if (el) el.value = value;
  });
}

function selectAppliance(id) {
  state.appliance = id;
  state.type = state.catalogue.find((x) => x.id === id).types[0].id;
  renderAppliances(); renderTypes(); renderFields();
  clearPhoto();
  state.lastRaw = null; $("result").hidden = true;
}

async function loadCatalogue() {
  const keep = currentFieldValues();
  try {
    state.catalogue = await (await fetch("/api/appliances?lang=" + state.lang)).json();
  } catch {
    $("appliances").innerHTML = notes([tx("loadFail")], "error"); return;
  }
  if (!state.appliance) { selectAppliance(state.catalogue[0].id); return; }
  renderAppliances(); renderTypes(); renderFields(keep);
}

$("appliances").addEventListener("click", (e) => { const b = e.target.closest(".tile"); if (b) selectAppliance(b.dataset.id); });
$("types").addEventListener("click", (e) => { const b = e.target.closest(".type"); if (b) { state.type = b.dataset.id; renderTypes(); } });

/* =================== photo: upload, drag & drop =================== */
function setPhoto(file) {
  if (!file || !file.type.startsWith("image/")) return;
  state.photo = file;
  URL.revokeObjectURL($("previewImg").src);
  $("previewImg").src = URL.createObjectURL(file);
  $("preview").hidden = false; $("dropHint").hidden = true;
}
function clearPhoto() {
  state.photo = null; $("file").value = ""; $("fileCam").value = "";
  $("preview").hidden = true; $("dropHint").hidden = false;
}
$("uploadBtn").addEventListener("click", () => $("file").click());
$("file").addEventListener("change", (e) => setPhoto(e.target.files[0]));
$("fileCam").addEventListener("change", (e) => setPhoto(e.target.files[0]));
$("removeImg").addEventListener("click", clearPhoto);
const drop = $("drop");
["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("over"); }));
["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
drop.addEventListener("drop", (e) => setPhoto(e.dataTransfer.files[0]));

/* =================== photo: live camera =================== */
const cam = { stream: null, facing: "environment" };

function camMessage(key) {
  $("camMsg").textContent = key ? tx(key) : ""; $("camMsg").hidden = !key;
}
function stopStream() {
  if (cam.stream) cam.stream.getTracks().forEach((t) => t.stop());
  cam.stream = null; $("video").srcObject = null;
}
async function startStream() {
  stopStream(); camMessage(null);
  const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: cam.facing } }, audio: false });
  // The window may have been closed while the browser was asking for permission: don't leave the camera on.
  if ($("camModal").hidden) { stream.getTracks().forEach((t) => t.stop()); return; }
  cam.stream = stream;
  $("video").srcObject = cam.stream;
}
async function openCamera() {
  // Without getUserMedia (e.g. plain http on a phone) fall back to the phone's own camera app.
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { $("fileCam").click(); return; }
  $("camModal").hidden = false;
  try { await startStream(); } catch (err) {
    camMessage(err.name === "NotAllowedError" || err.name === "SecurityError" ? "camDenied"
      : err.name === "NotFoundError" || err.name === "OverconstrainedError" ? "camNone" : "camError");
  }
}
function closeCamera() { stopStream(); $("camModal").hidden = true; }
function capture() {
  const v = $("video");
  if (!v.videoWidth) return;
  const c = document.createElement("canvas");
  c.width = v.videoWidth; c.height = v.videoHeight;
  c.getContext("2d").drawImage(v, 0, 0);
  c.toBlob((blob) => {
    if (!blob) return;
    setPhoto(new File([blob], "camera.jpg", { type: "image/jpeg" }));
    closeCamera();
  }, "image/jpeg", 0.92);
}
$("takeBtn").addEventListener("click", openCamera);
$("camClose").addEventListener("click", closeCamera);
$("camShot").addEventListener("click", capture);
$("camFlip").addEventListener("click", async () => {
  cam.facing = cam.facing === "environment" ? "user" : "environment";
  try { await startStream(); } catch { camMessage("camError"); }
});
$("camModal").addEventListener("click", (e) => { if (e.target === $("camModal")) closeCamera(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("camModal").hidden) closeCamera(); });

/* =================== results =================== */

/* the wash-tub symbol printed on care labels, with the temperature in it */
function tub(temperature) {
  const n = String(temperature).match(/\d+/);
  const label = n ? n[0] : String(temperature);
  return `<svg class="tub" viewBox="0 0 84 62" aria-hidden="true"><path d="M4 8l9 48h58l9-48M6 18q9-8 18 0t18 0 18 0 18 0"/>
    <text x="42" y="46" font-size="${label.length > 3 ? 15 : 22}">${esc(label)}</text></svg>`;
}

function renderLaundry(r) {
  return `<h3>${esc(r.summary)}</h3><div class="pile" aria-hidden="true">${r.loads.map((l) => `<i class="${esc(l.group)}" style="--p:${l.share_pct}"></i>`).join("")}</div>` +
    r.loads.map((l) => `<div class="item load">${tub(l.temperature)}
      <div><h4>${esc(l.name)} <span class="muted">${l.share_pct}%</span></h4>
        ${facts([["program", l.program], ["temp", l.temperature], ["spin", typeof l.spin_rpm === "number" ? `${l.spin_rpm} ${tx("rpm")}` : l.spin_rpm]])}
        ${tips(l.tips)}</div></div>`).join("") + after(notes(r.notes));
}

function renderRecipes(r) {
  return `<h3>${esc(r.summary)}</h3>` + r.recipes.map((x) =>
    `<div class="item"><h4>${esc(x.name)} <span class="muted">${x.minutes} ${esc(tx("min"))}</span></h4>
      ${x.ready_to_cook ? `<span class="ok">${esc(tx("ready"))}</span>` : `<span class="miss">${esc(tx("missing"))} ${esc(x.missing.join(", "))}</span>`}
      <p>${esc(x.steps)}</p></div>`).join("") + after(notes(r.notes) + notes(r.storage_tips));
}

/* the thermostat knob: 50 to 250 degrees over three quarters of a turn */
function knob(c) {
  const angle = (t) => -135 + ((Math.min(250, Math.max(50, t)) - 50) / 200) * 270;
  const ticks = [50, 75, 100, 125, 150, 175, 200, 225, 250].map((t) => `<path class="tick" d="M60 3v7" transform="rotate(${angle(t)} 60 60)"/>`).join("");
  return `<svg class="knob" viewBox="0 0 120 112" aria-hidden="true">${ticks}<circle class="face" cx="60" cy="60" r="43"/>
    <path class="mark" d="M60 22v9" transform="rotate(${angle(c)} 60 60)"/><text x="60" y="68">${c}°</text></svg>`;
}

function renderOven(r) {
  return r.plans.map((p) =>
    `<div class="item bake">${knob(p.temperature_c)}
      <div><h4>${esc(p.food)}</h4>
        ${facts([["temp", `${p.temperature_c}°C / ${p.temperature_f}°F`], ["gasMark", p.gas_mark], ["time", `${p.minutes} ${tx("min")}`],
          ["mode", p.mode], ["rack", p.rack], ["preheat", `${p.preheat_minutes} ${tx("min")}`]])}
        ${tips(p.tips)}</div></div>`).join("") +
    after((r.combined ? `<p class="note"><b>${esc(tx("together"))}</b> ${esc(r.combined.message)}</p>` : "") + notes(r.notes));
}

function renderOutfit(r) {
  const unknown = r.not_recognised || [];
  return `<h3>${esc(tx("outfit"))}</h3>${facts(r.outfit.map((o) => ["cat_" + o.category, o.item]))}` +
    after(notes(r.warnings) + (unknown.length ? notes([`${tx("notRecognised")} ${unknown.join(", ")}`]) : ""));
}

function renderPlant(r) {
  return `<h3>${esc(r.plant)}</h3><p class="note"><b>${esc(r.action)}</b></p><br>
    ${facts([["watering", tx("every", { n: r.water_every_days })], ["light", r.light]])}` + after(notes(r.notes));
}

function render(r) {
  if (r.status === "ok" && r.loads) return renderLaundry(r);
  if (r.status === "ok" && r.recipes) return renderRecipes(r);
  if (r.status === "ok" && r.plans) return renderOven(r);
  if (r.status === "ok" && r.outfit) return renderOutfit(r);
  if (r.status === "ok" && r.action) return renderPlant(r);
  if (r.status === "error") return notes([r.message || r.error || tx("generic")], "error");
  if (r.status === "not_implemented") return notes([r.message], "warn");
  return notes([r.error || tx("generic")], "error");
}

/* The server always answers in English; we translate it for display (and again if the language changes). */
async function showResult(raw) {
  state.lastRaw = raw;
  let shown = raw;
  if (state.lang !== "en") {
    try {
      const res = await fetch("/api/translate", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ result: raw, lang: state.lang }) });
      if (res.ok) shown = await res.json();
    } catch { /* show the English result rather than nothing */ }
  }
  $("result").innerHTML = render(shown);
  $("result").hidden = false;
}

/* =================== analyze =================== */
const MIN_BUSY_MS = 700;  // the local server answers instantly: leave time to see the appliance respond
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

$("go").addEventListener("click", async () => {
  const btn = $("go"), asked = state.appliance;
  const fd = new FormData();
  fd.append("device_type", state.type);
  Object.entries(currentFieldValues()).forEach(([k, v]) => fd.append(k, v));
  if (state.photo) fd.append("image", state.photo);

  btn.disabled = true; document.body.classList.add("busy"); $("goText").textContent = tx("analyzing");
  const started = Date.now();
  try {
    const res = await fetch("/api/analyze/" + state.appliance, { method: "POST", body: fd });
    const data = await res.json();
    await wait(MIN_BUSY_MS - (Date.now() - started));
    if (state.appliance === asked) await showResult(data);  // else the user already moved on
  } catch {
    await wait(MIN_BUSY_MS - (Date.now() - started));
    if (state.appliance === asked) { $("result").innerHTML = notes([tx("serverDown")], "error"); state.lastRaw = null; $("result").hidden = false; }
  } finally {
    btn.disabled = false; document.body.classList.remove("busy"); $("goText").textContent = tx("analyze");
    if (matchMedia("(max-width: 760px)").matches && !$("result").hidden) $("result").scrollIntoView({ behavior: "smooth", block: "start" });
  }
});

/* =================== boot =================== */
state.lang = initialLang();
applyStaticText();
loadCatalogue();
