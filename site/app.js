(() => {
  const D = window.DATA, M = D.m1;
  const BLUE = "#005eb8", ORANGE = "#c2540a", LIGHT = "#b9cde6";
  const NS = "http://www.w3.org/2000/svg";
  const $ = (s) => document.querySelector(s);
  const fmt = (n) => (n == null ? "n/a" : Math.round(n).toLocaleString("en-GB"));
  const pct = (x, d = 1) => (x == null ? "n/a" : (x * 100).toFixed(d) + "%");
  const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const monthLabel = (m, long) => { const [y, mo] = m.split("-"); return MON[+mo - 1] + " " + (long ? y : y.slice(2)); };

  function svg(tag, attrs = {}, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function h(tag, attrs = {}, text) {
    const e = document.createElement(tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---------- tooltip ---------- */
  const tip = $("#tip");
  function showTip(ev, title, rows) {
    tip.replaceChildren();
    tip.appendChild(h("div", { class: "t" }, title));
    rows.forEach(([name, val, color]) => {
      const r = h("div", { class: "r" });
      const l = h("span");
      if (color) { const k = h("i"); k.style.borderColor = color; l.appendChild(k); }
      l.appendChild(document.createTextNode(name));
      r.appendChild(l); r.appendChild(h("b", {}, val));
      tip.appendChild(r);
    });
    tip.hidden = false;
    const w = tip.offsetWidth, hh = tip.offsetHeight;
    let x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + w > innerWidth - 8) x = ev.clientX - w - 14;
    if (y + hh > innerHeight - 8) y = ev.clientY - hh - 14;
    tip.style.left = Math.max(8, x) + "px"; tip.style.top = Math.max(8, y) + "px";
  }
  const hideTip = () => { tip.hidden = true; };
  function attachTip(node, fn) {
    node.addEventListener("pointermove", (e) => fn(e));
    node.addEventListener("pointerleave", hideTip);
    node.addEventListener("focus", () => { const r = node.getBoundingClientRect(); fn({ clientX: r.left + r.width / 2, clientY: r.top }); });
    node.addEventListener("blur", hideTip);
  }


  function nice(max) {
    const p = Math.pow(10, Math.floor(Math.log10(max))), f = max / p;
    return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 4 ? 4 : f <= 8 ? 8 : 10) * p;
  }

  function hbar(host, rows, max, opts = {}) {
    // rows: {name, value, label, tip:[title, rows], mark}
    host.replaceChildren();
    rows.forEach((r) => {
      const row = h("div", { class: "hrow", tabindex: 0 });
      const n = h("span", { class: "n", title: r.name }, r.name);
      const bar = h("span", { class: "bar" });
      const b = h("b"); b.style.width = Math.max(0.5, (r.value / max) * 100) + "%"; if (r.color) b.style.background = r.color;
      bar.appendChild(b);
      if (r.mark != null) { const u = h("u"); u.style.left = (r.mark / max) * 100 + "%"; bar.appendChild(u); }
      row.append(n, bar, h("span", { class: "v" }, r.label));
      attachTip(row, (ev) => showTip(ev, r.tip[0], r.tip[1]));
      host.appendChild(row);
    });
  }

  /* ---------- M1 freight charts ---------- */
  const FS = { dir: "all", day: "all" };
  document.querySelectorAll('input[name="dir"]').forEach((r) => r.addEventListener("change", () => { FS.dir = r.value; renderFr(); }));
  document.querySelectorAll('input[name="daytype"]').forEach((r) => r.addEventListener("change", () => { FS.day = r.value; renderFr(); }));
  const DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const sum0 = () => ({ veh: 0, hgv: 0, iv: 0, slow: 0, hs: 0, dl: 0 });
  const add = (a, r, o) => { a.veh += r[o]; a.hgv += r[o + 1]; a.iv += r[o + 2]; a.slow += r[o + 3]; a.hs += r[o + 4]; a.dl += r[o + 5]; };
  const dayOk = (dow) => FS.day === "all" || (FS.day === "wd" ? dow < 5 : dow >= 5);
  const dirOk = (d) => FS.dir === "all" || +FS.dir === d;

  function colChart(host, labels, vals, f, unit, tickEvery) {
    host.replaceChildren();
    const W = Math.max(300, host.clientWidth), H = 250, L = 46, R = 8, T = 12, B = 30;
    const top = nice(Math.max(...vals, 1e-9) * 1.08);
    const bw = (W - L - R) / vals.length;
    let every = tickEvery; while (every * bw < 40) every *= 2; // keep axis labels from overlapping on narrow screens
    const title = host.closest("figure")?.querySelector(".ptitle")?.textContent || "";
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "group", "aria-label": title }, host);
    const g = svg("g", { class: "grid" }, s), ax = svg("g", { class: "axis" }, s);
    for (let k = 0; k <= 4; k++) {
      const v = (top * k) / 4, yy = T + (1 - v / top) * (H - T - B);
      svg("line", { x1: L, x2: W - R, y1: yy, y2: yy }, g);
      const t = svg("text", { x: L - 6, y: yy + 4, "text-anchor": "end" }, ax); t.textContent = f(v, true);
    }
    const mx = Math.max(...vals);
    vals.forEach((v, i) => {
      const bh = (v / top) * (H - T - B), x = L + i * bw + bw * 0.15, w = bw * 0.7, y = H - B - bh;
      const r = svg("rect", { x, y, width: w, height: Math.max(0.5, bh), rx: 2, fill: BLUE, tabindex: 0, "aria-label": labels[i] + ": " + f(v) }, s);
      attachTip(r, (ev) => showTip(ev, labels[i], [[unit, f(v)]]));
      if (i % every === 0) { const t = svg("text", { x: x + w / 2, y: H - 10, "text-anchor": "middle" }, ax); t.textContent = labels[i].length > 6 ? labels[i].replace(/ 20(\d\d)$/, " $1") : labels[i].slice(0, 5); }
    });
  }

  function renderFr() {
    const T = sum0(), hour = Array.from({ length: 24 }, sum0), sec = M.sections.map(sum0), dow = Array.from({ length: 7 }, sum0);
    M.rows.forEach((r) => { if (!dirOk(r[0]) || !dayOk(r[2])) return; add(T, r, 4); add(hour[r[3]], r, 4); add(sec[r[1]], r, 4); });
    const mon = M.months.map(() => sum0());
    M.mrows.forEach((r) => { if (!dirOk(r[0]) || !(FS.day === "all" || (FS.day === "wd") === (r[1] === 0))) return; add(mon[r[2]], r, 3); });
    const tiles = $("#fr-tiles"); tiles.replaceChildren();
    [
      ["HGV share of vehicles", pct(T.hgv / T.veh), fmt(T.hgv) + " of " + fmt(T.veh) + " detector counts"],
      ["Slow quarter-hours", pct(T.slow / T.iv, 2), "average speed under 50 mph"],
      ["HGV delay hours", fmt(T.dl), T.hs ? (T.dl * 60 / T.hs).toFixed(1) + " min per HGV in slow traffic" : ""],
      ["Value of that time", "£" + (T.dl * M.rate / 1e6).toFixed(2) + "m", "at £" + M.rate + " per vehicle-hour"],
    ].forEach(([k, v, d]) => { const x = h("div", { class: "tile" }); x.append(h("div", { class: "k" }, k), h("div", { class: "v" }, v), h("div", { class: "d" }, d)); tiles.appendChild(x); });
    const hl = hour.map((_, i) => String(i).padStart(2, "0") + ":00");
    colChart($("#fr-hgv"), hl, hour.map((a) => (a.veh ? a.hgv / a.veh : 0)), (v, ax) => pct(v, ax ? 0 : 1), "HGV share", 3);
    colChart($("#fr-hour"), hl, hour.map((a) => a.dl), (v) => fmt(v), "HGV delay hours", 3);
    colChart($("#fr-mon"), M.months.map((m) => monthLabel(m, true)), mon.map((a) => a.dl), (v) => fmt(v), "HGV delay hours", 2);
    const rows = M.sections.map((n, i) => ({ name: n, value: sec[i].dl, label: fmt(sec[i].dl), tip: [n, [["HGV delay hours", fmt(sec[i].dl)], ["Slow quarter-hours", pct(sec[i].slow / sec[i].iv, 2)], ["HGV share", pct(sec[i].hgv / sec[i].veh)], ["Section length", M.km[i].toFixed(1) + " km by road (mean of both directions)"]]] }));
    hbar($("#fr-sec"), rows, Math.max(1, ...rows.map((r) => r.value)));
  }

  /* ---------- screenshots lightbox ---------- */
  const lb = $("#lightbox") || h("dialog"), lbi = lb.querySelector("img") || h("img");
  document.querySelectorAll(".shot").forEach((b) => b.addEventListener("click", () => { lbi.src = b.dataset.src; lbi.alt = b.dataset.alt; lb.showModal(); }));
  lb.addEventListener("click", (ev) => { if (ev.target === lb || ev.target.classList.contains("close")) lb.close(); });

  /* ---------- go ---------- */
  const all = () => { renderFr(); };
  all();
  let rt; addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(all, 150); });
})();
