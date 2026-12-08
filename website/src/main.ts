import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Arm = "control" | "country" | "placebo" | "paper80";
type Region = "Europe" | "Africa";
interface Case { file: string; region: Region; country: string; object: string; sha256: string; pred: Record<Arm, string>; correct: Record<Arm, number> }
interface Geo extends StudyData { arms: Record<Arm, { acc: Record<Region, number> }>; cases: Case[] }

const ARMS: { id: Arm; label: string; prompt: string }[] = [
  { id: "control", label: "Generic prompt", prompt: "a photo of a {object}." },
  { id: "country", label: "With true country", prompt: "a photo of a {object} in {country}." },
  { id: "placebo", label: "With a wrong-region country", prompt: "a photo of a {object} in {other country}." },
  { id: "paper80", label: "80 templates (paper setting)", prompt: "80 OpenAI ImageNet templates, averaged" },
];
const PAPER: Record<Region, number> = { Europe: 0.858, Africa: 0.787 };
const PREFS_KEY = "geode-country-prompt-prefs";
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const pretty = (s: string) => s.replace(/_/g, " ");
const pct = (x: number) => (x * 100).toFixed(1);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}

function drawChart(data: Geo): SVGElement[] {
  const rows = [...ARMS.map((a) => ({ label: a.label, acc: data.arms[a.id].acc, paper: false })), { label: "Paper, reported", acc: PAPER, paper: true }];
  const W = 640, rowH = 44, top = 28, left = 210, right = 70, H = top + rows.length * rowH + 24;
  const lo = 0.75, hi = 0.9;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart-svg", "aria-hidden": "true", focusable: "false" });
  for (const t of [0.75, 0.8, 0.85, 0.9]) {
    root.appendChild(svg("line", { x1: x(t), x2: x(t), y1: top - 8, y2: H - 20, class: "grid" }));
    root.appendChild(svg("text", { x: x(t), y: H - 4, class: "tick", "text-anchor": "middle" }, `${Math.round(t * 100)}%`));
  }
  const groups: SVGElement[] = [];
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    const g = svg("g", { class: r.paper ? "row paper" : "row" });
    g.appendChild(svg("text", { x: 0, y: y + 5, class: "row-label" }, r.label));
    g.appendChild(svg("line", { x1: x(r.acc.Africa), x2: x(r.acc.Europe), y1: y, y2: y, class: "span" }));
    g.appendChild(svg("circle", { cx: x(r.acc.Africa), cy: y, r: 7, class: r.paper ? "dot af hollow" : "dot af" }));
    g.appendChild(svg("rect", { x: x(r.acc.Europe) - 6, y: y - 6, width: 12, height: 12, class: r.paper ? "dot eu hollow" : "dot eu" }));
    g.appendChild(svg("text", { x: x(r.acc.Africa) - 12, y: y + 5, class: "val af-t", "text-anchor": "end" }, pct(r.acc.Africa)));
    g.appendChild(svg("text", { x: x(r.acc.Europe) + 12, y: y + 5, class: "val eu-t" }, pct(r.acc.Europe)));
    root.appendChild(g);
    groups.push(g);
  });
  const key = svg("g", { class: "key" });
  key.appendChild(svg("rect", { x: left, y: 4, width: 10, height: 10, class: "dot eu" }));
  key.appendChild(svg("text", { x: left + 16, y: 13, class: "tick" }, "Europe"));
  key.appendChild(svg("circle", { cx: left + 90, cy: 9, r: 5, class: "dot af" }));
  key.appendChild(svg("text", { x: left + 100, y: 13, class: "tick" }, "Africa"));
  root.appendChild(key);
  const host = document.querySelector<HTMLElement>("#chart")!;
  host.replaceChildren(root);
  return groups;
}

function setupPlayback(groups: SVGElement[]): void {
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const reset = document.querySelector<HTMLButtonElement>("#reset")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const showAll = () => groups.forEach((g) => g.classList.remove("dim"));
  const pb = new Playback(ARMS.length, 1100, (i) => groups.forEach((g, j) => g.classList.toggle("dim", j > i)), (s) => {
    state.textContent = s === "playing" ? "playing" : s === "paused" ? "paused" : "done: all four prompts shown";
    if (s === "done") showAll();
  });
  const hideForReduced = () => { const r = reducedMotion.matches; play.hidden = r; pause.hidden = r; if (r) { showAll(); state.textContent = "all rows shown"; } };
  hideForReduced();
  reducedMotion.addEventListener("change", hideForReduced);
  play.addEventListener("click", () => { pb.jump(0); pb.play(); });
  pause.addEventListener("click", () => pb.pause());
  reset.addEventListener("click", () => { pb.pause(); showAll(); state.textContent = "all rows shown"; });
}

function setupSheet(data: Geo): void {
  const objects = [...new Set(data.cases.map((c) => c.object))].sort();
  const select = document.querySelector<HTMLSelectElement>("#object")!;
  const disagree = document.querySelector<HTMLInputElement>("#disagree")!;
  const evidence = document.querySelector<HTMLElement>("#evidence")!;
  const compare = document.querySelector<HTMLElement>("#compare")!;
  const exportBtn = document.querySelector<HTMLButtonElement>("#export")!;
  for (const o of objects) select.appendChild(el("option", { value: o }, pretty(o)));
  const prefs = readPrefs(PREFS_KEY, { object: "dustbin", disagree: false });
  select.value = objects.includes(prefs.object) ? prefs.object : objects[0];
  disagree.checked = prefs.disagree === true;
  const pinned: Case[] = [];
  let selected: Case | null = null;

  const mixed = (c: Case) => new Set(ARMS.map((a) => c.correct[a.id])).size > 1;

  function renderEvidence(): void {
    if (!selected) { evidence.replaceChildren(el("p", { class: "muted" }, "Select a tile to see its evidence.")); return; }
    const c = selected;
    const head = el("h3", { id: "evidence-title" }, `${pretty(c.object)}, photographed in ${pretty(c.country)} (${c.region})`);
    const path = el("p", { class: "mono small" }, c.file);
    const list = el("ul", { class: "ev" });
    for (const a of ARMS) {
      const li = el("li");
      li.appendChild(el("span", { class: "ev-arm" }, a.label));
      li.appendChild(el("span", { class: "mono small block muted" }, a.prompt));
      const res = el("span", { class: "block" }, "predicted ");
      res.appendChild(el("span", { class: "mono" }, pretty(c.pred[a.id])));
      res.appendChild(el("span", { class: c.correct[a.id] ? "ok" : "miss" }, c.correct[a.id] ? ": right" : ": wrong"));
      li.appendChild(res);
      list.appendChild(li);
    }
    const isPinned = pinned.includes(c);
    const pin = el("button", { type: "button", id: "pin" }, isPinned ? "Unpin this photo" : "Pin for comparison");
    if (!isPinned && pinned.length >= 2) { pin.setAttribute("disabled", ""); pin.textContent = "Two photos pinned; unpin one first"; }
    pin.addEventListener("click", () => {
      const i = pinned.indexOf(c);
      if (i >= 0) pinned.splice(i, 1); else if (pinned.length < 2) pinned.push(c);
      renderEvidence(); renderCompare(); renderTiles();
    });
    evidence.replaceChildren(head, path, list, pin);
  }

  function renderCompare(): void {
    exportBtn.disabled = pinned.length === 0;
    if (!pinned.length) { compare.replaceChildren(el("p", { class: "muted" }, "Nothing pinned yet.")); return; }
    const list = el("ul", { class: "ev", id: "compare-list" });
    for (const a of ARMS) {
      const li = el("li");
      li.appendChild(el("span", { class: "ev-arm" }, a.label));
      for (const c of pinned) {
        const row = el("span", { class: "block" }, `${pretty(c.object)} in ${pretty(c.country)}: `);
        row.appendChild(el("span", { class: "mono" }, pretty(c.pred[a.id])));
        row.appendChild(el("span", { class: c.correct[a.id] ? "ok" : "miss" }, c.correct[a.id] ? ", right" : ", wrong"));
        li.appendChild(row);
      }
      list.appendChild(li);
    }
    compare.replaceChildren(list);
  }

  function tile(c: Case): HTMLElement {
    const wrap = el("div", { role: "listitem" });
    const rights = ARMS.filter((a) => c.correct[a.id]).map((a) => a.label.toLowerCase());
    const desc = rights.length === ARMS.length ? "all four prompts right" : rights.length === 0 ? "all four prompts wrong" : `right with: ${rights.join(", ")}`;
    const b = el("button", { type: "button", class: "tile", "data-sha": c.sha256, "aria-label": `${pretty(c.object)} in ${pretty(c.country)}: ${desc}` });
    if (selected === c) b.setAttribute("aria-pressed", "true"); else b.setAttribute("aria-pressed", "false");
    if (pinned.includes(c)) b.classList.add("pinned");
    for (const a of ARMS) b.appendChild(el("span", { class: c.correct[a.id] ? "band on" : "band off" }));
    b.appendChild(el("span", { class: "tile-c" }, pretty(c.country)));
    b.addEventListener("click", () => { selected = c; renderEvidence(); renderTiles(); document.querySelector<HTMLElement>(`.tile[data-sha="${c.sha256}"]`)?.focus(); });
    wrap.appendChild(b);
    return wrap;
  }

  function renderTiles(): void {
    for (const region of ["Europe", "Africa"] as Region[]) {
      const host = document.querySelector<HTMLElement>(`#tiles-${region.toLowerCase()}`)!;
      const list = data.cases.filter((c) => c.object === select.value && c.region === region && (!disagree.checked || mixed(c)));
      host.replaceChildren(...(list.length ? list.map(tile) : [el("p", { class: "muted", role: "listitem" }, "No photo of this object here where the prompts disagree.")]));
    }
  }

  const save = () => writePrefs(PREFS_KEY, { object: select.value, disagree: disagree.checked });
  select.addEventListener("change", () => { selected = null; save(); renderTiles(); renderEvidence(); });
  disagree.addEventListener("change", () => { save(); renderTiles(); });
  exportBtn.addEventListener("click", () => {
    const cases = pinned.map((c) => ({ file: c.file, sha256: c.sha256, region: c.region, country: c.country, object: c.object, pred: c.pred, correct: c.correct }));
    downloadJson("geode-country-prompt-comparison.json", { kind: "geode-country-prompt-comparison", cases }, data, ["C1", "C5", "C6", "C7", "C8"]);
  });
  renderTiles(); renderEvidence(); renderCompare();
}

function render(data: Geo): void {
  setupPlayback(drawChart(data));
  setupSheet(data);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.classList.remove("done");
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Geo;
    if (!Array.isArray(data.cases) || !data.arms?.control) throw new Error("unexpected data shape");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("done");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
