import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface ArmRow { final_regret: number; late_rho_bias: number; late_optimal_frac: number }
interface SeedRow { seed: number; control_p95: ArmRow; treatment_mean: ArmRow; diff_final_regret: number }

const PREFS_KEY = "study-120-bench";
const SAVED_SEED = 1000;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const SVG = "http://www.w3.org/2000/svg";

const f1 = (x: number) => x.toFixed(1);
const fBias = (x: number) => (x >= 0 ? "+" : "") + x.toFixed(4);
const fFrac = (x: number) => x.toFixed(3);

function svg(tag: string, attrs: Record<string, string | number>, parent?: Element): SVGElement {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  if (parent) parent.appendChild(el);
  return el;
}

// The recorder strip: rho* as the centre rule, one pen tick per arm at its late-phase bias.
function strip(row: SeedRow, labelId: string): SVGElement {
  const w = 480, h = 132, mid = h / 2, span = 0.045;
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-labelledby": labelId, class: "strip" });
  for (let i = 1; i < 12; i++) svg("line", { x1: (w * i) / 12, x2: (w * i) / 12, y1: 0, y2: h, class: "grid" }, root);
  for (const dy of [-0.03, -0.015, 0.015, 0.03]) svg("line", { x1: 0, x2: w, y1: mid - (dy / span) * mid, y2: mid - (dy / span) * mid, class: "grid" }, root);
  svg("line", { x1: 0, x2: w, y1: mid, y2: mid, class: "rule" }, root);
  const t = svg("text", { x: 8, y: mid - 6, class: "rule-label" }, root); t.textContent = "rho*";
  const pen = (bias: number, x: number, cls: string, label: string) => {
    const y = mid - (Math.max(-span, Math.min(span, bias)) / span) * mid;
    svg("line", { x1: x, x2: x, y1: mid, y2: y, class: `stem ${cls}` }, root);
    svg(cls === "ctl" ? "rect" : "circle", cls === "ctl" ? { x: x - 6, y: y - 6, width: 12, height: 12, class: `mark ${cls}` } : { cx: x, cy: y, r: 6, class: `mark ${cls}` }, root);
    const lt = svg("text", { x: x + 12, y: y + 4, class: `pen-label ${cls}` }, root);
    lt.textContent = `${label} ${fBias(bias)}`;
  };
  pen(row.control_p95.late_rho_bias, 96, "ctl", "95th percentile");
  pen(row.treatment_mean.late_rho_bias, 270, "trt", "posterior mean");
  return root;
}

function facts(dl: HTMLElement, row: SeedRow): void {
  dl.replaceChildren();
  const add = (k: string, v: string) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v; dd.className = "mono";
    dl.append(dt, dd);
  };
  add("Late bias, 95th percentile", fBias(row.control_p95.late_rho_bias));
  add("Late bias, posterior mean", fBias(row.treatment_mean.late_rho_bias));
  add("Final regret, 95th percentile", f1(row.control_p95.final_regret));
  add("Final regret, posterior mean", f1(row.treatment_mean.final_regret));
  add("Lower on this seed", row.diff_final_regret < 0 ? "posterior mean" : "95th percentile");
}

function sheet(rows: SeedRow[]): void {
  const box = $("#sheet");
  box.replaceChildren();
  const table = document.createElement("table");
  const cap = document.createElement("caption");
  cap.textContent = `Evidence for seed ${rows[0].seed}` + (rows[1] ? ` and seed ${rows[1].seed}` : "");
  table.appendChild(cap);
  const head = table.createTHead().insertRow();
  for (const h of ["Seed and arm", "Final regret", "Late bias of rho_hat", "Late optimal fraction"]) {
    const th = document.createElement("th"); th.scope = "col"; th.textContent = h; head.appendChild(th);
  }
  const body = table.createTBody();
  for (const r of rows) {
    for (const [arm, label] of [["control_p95", "95th percentile"], ["treatment_mean", "posterior mean"]] as const) {
      const tr = body.insertRow();
      const th = document.createElement("th"); th.scope = "row"; th.textContent = `${r.seed}, ${label}`; tr.appendChild(th);
      for (const v of [f1(r[arm].final_regret), fBias(r[arm].late_rho_bias), fFrac(r[arm].late_optimal_frac)]) {
        const td = tr.insertCell(); td.textContent = v; td.className = "mono";
      }
    }
  }
  const region = document.createElement("div");
  region.className = "scroll-region"; region.setAttribute("role", "region"); region.setAttribute("aria-label", "Evidence table"); region.tabIndex = 0;
  region.appendChild(table);
  const diff = document.createElement("p");
  diff.id = "result";
  diff.textContent = rows.map((r) => `Seed ${r.seed}: posterior mean minus 95th percentile ${r.diff_final_regret >= 0 ? "+" : ""}${f1(r.diff_final_regret)}`).join(". ");
  box.append(region, diff);
}

function chart(rows: SeedRow[], sel: number, cmp: number): void {
  const w = 720, h = 260, padL = 48, padR = 12, padT = 12, padB = 32, lim = 800;
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": `Paired differences in final regret for ${rows.length} seeds; selected seed ${sel}`, class: "diff-chart" });
  const x = (i: number) => padL + ((w - padL - padR) * (i + 0.5)) / rows.length;
  const y = (v: number) => padT + ((lim - v) / (2 * lim)) * (h - padT - padB);
  for (const v of [-500, 500]) {
    svg("line", { x1: padL, x2: w - padR, y1: y(v), y2: y(v), class: "grid" }, root);
    const t = svg("text", { x: padL - 6, y: y(v) + 4, class: "axis", "text-anchor": "end" }, root); t.textContent = String(v);
  }
  svg("line", { x1: padL, x2: w - padR, y1: y(0), y2: y(0), class: "rule" }, root);
  const z = svg("text", { x: padL - 6, y: y(0) + 4, class: "axis", "text-anchor": "end" }, root); z.textContent = "0";
  rows.forEach((r, i) => {
    const cx = x(i), cy = y(r.diff_final_regret);
    if (r.seed === sel) svg("rect", { x: cx - 9, y: padT, width: 18, height: h - padT - padB, class: "hl" }, root);
    svg("line", { x1: cx, x2: cx, y1: y(0), y2: cy, class: "stem" }, root);
    svg("circle", { cx, cy, r: 4.5, class: r.diff_final_regret < 0 ? "dot win" : "dot" }, root);
    if (r.seed === cmp && cmp !== sel) svg("circle", { cx, cy, r: 9, class: "ring" }, root);
    if (i % 5 === 0 || i === rows.length - 1) {
      const t = svg("text", { x: cx, y: h - 10, class: "axis", "text-anchor": "middle" }, root); t.textContent = String(r.seed);
    }
  });
  $("#chart").replaceChildren(root);
}

function render(data: StudyData): void {
  const rows = data.seeds as SeedRow[];
  const bySeed = new Map(rows.map((r) => [r.seed, r]));
  const saved = bySeed.get(SAVED_SEED)!;
  $("#saved-seed").textContent = `seed ${saved.seed}`;
  $("#saved-strip").replaceChildren(strip(saved, "saved-cap"));
  facts($("#saved-facts"), saved);

  const prefs = readPrefs(PREFS_KEY, { seed: SAVED_SEED, compare: rows[1].seed });
  let sel = bySeed.has(Number(prefs.seed)) ? Number(prefs.seed) : SAVED_SEED;
  let cmp = bySeed.has(Number(prefs.compare)) ? Number(prefs.compare) : rows[1].seed;
  const seedPick = $<HTMLSelectElement>("#seed-pick");
  const cmpPick = $<HTMLSelectElement>("#compare-pick");
  for (const pick of [seedPick, cmpPick]) {
    pick.replaceChildren(...rows.map((r) => new Option(`Seed ${r.seed}`, String(r.seed))));
  }
  const update = () => {
    seedPick.value = String(sel); cmpPick.value = String(cmp);
    const shown = cmp === sel ? [bySeed.get(sel)!] : [bySeed.get(sel)!, bySeed.get(cmp)!];
    sheet(shown);
    chart(rows, sel, cmp);
    writePrefs(PREFS_KEY, { seed: sel, compare: cmp });
  };
  const index = () => rows.findIndex((r) => r.seed === sel);
  const playstate = $("#playstate");
  const playback = new Playback(rows.length, 700, (i) => { sel = rows[i].seed; update(); }, (s) => { playstate.textContent = s; });
  seedPick.onchange = () => { sel = Number(seedPick.value); update(); };
  cmpPick.onchange = () => { cmp = Number(cmpPick.value); update(); };
  $("#prev").onclick = () => playback.jump((index() - 1 + rows.length) % rows.length);
  $("#next").onclick = () => playback.jump((index() + 1) % rows.length);
  $("#play").onclick = () => { playback.jump(index()); playback.play(); };
  $("#pause").onclick = () => playback.pause();
  const syncMotion = () => { $("#play").hidden = reducedMotion.matches; $("#pause").hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  $("#export").onclick = () => {
    const pick = (s: number) => ({ ...bySeed.get(s)! });
    downloadJson(`seed-${sel}-vs-${cmp}.json`, { kind: "seed comparison", setting: "E1, K = 5, T = 30000", selected: pick(sel), compare: pick(cmp) }, data, ["C1", "C3", "C5", "C13"]);
  };
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.seeds) || (data.seeds as unknown[]).length === 0) throw new Error("no seeds");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
