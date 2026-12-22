(function () {
  "use strict";
  const D = window.SPEAKER_DATA;
  if (!D) return;
  const NS = "http://www.w3.org/2000/svg";
  const svgEl = (name, attrs, text) => {
    const n = document.createElementNS(NS, name);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  };
  const el = (name, cls, text) => {
    const n = document.createElement(name);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };
  const key = (color) => {
    const k = el("span", "key");
    k.style.borderColor = color;
    return k;
  };
  const hz = (f) => (f >= 1000 ? (f / 1000).toFixed(f < 9950 ? 1 : 0) + " kHz" : Math.round(f) + " Hz");
  const tick = (f) => (f >= 1000 ? f / 1000 + "k" : String(f));

  function chart(id, o) {
    const root = document.getElementById(id);
    const f = o.f, series = o.series;
    const legend = el("div", "legend");
    series.forEach((s) => {
      const item = el("span");
      item.append(key(s.color), document.createTextNode(s.name));
      legend.append(item);
    });
    const plot = el("div", "plot");
    const tip = el("div", "tip");
    tip.hidden = true;
    plot.append(tip);
    root.append(legend, plot);

    let active = null, geo = null;

    function draw() {
      const W = Math.max(300, plot.clientWidth), H = W < 520 ? 270 : 340;
      const m = { l: 40, r: 12, t: 24, b: 40 };
      const x0 = Math.log(o.x[0]), x1 = Math.log(o.x[1]);
      const X = (v) => m.l + ((Math.log(v) - x0) / (x1 - x0)) * (W - m.l - m.r);
      const Y = (v) => m.t + ((o.y[1] - v) / (o.y[1] - o.y[0])) * (H - m.t - m.b);
      const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, tabindex: 0, role: "img", "aria-label": o.label + " Use the arrow keys to read values." });
      for (let v = o.y[0]; v <= o.y[1]; v += o.step) {
        svg.append(svgEl("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: v === o.y[0] ? "axis" : "grid" }));
        svg.append(svgEl("text", { x: m.l - 7, y: Y(v) + 4, "text-anchor": "end" }, v));
      }
      o.ticks.forEach((t) => {
        svg.append(svgEl("line", { x1: X(t), x2: X(t), y1: m.t, y2: H - m.b, class: "grid" }));
        if (W >= 520 || !o.skip.includes(t)) svg.append(svgEl("text", { x: X(t), y: H - m.b + 17, "text-anchor": t === o.x[1] ? "end" : "middle" }, tick(t)));
      });
      svg.append(svgEl("text", { x: m.l - 7, y: 12, "text-anchor": "start" }, o.unitTitle));
      svg.append(svgEl("text", { x: W - m.r, y: H - 5, "text-anchor": "end" }, "Frequency (Hz)"));
      const clip = id + "-clip", cp = svgEl("clipPath", { id: clip });
      cp.append(svgEl("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b }));
      svg.append(cp);
      series.forEach((s) => {
        let d = "", pen = false;
        s.data.forEach((v, i) => {
          if (v == null || f[i] > o.x[1] * 1.001) { pen = false; return; }
          d += (pen ? "L" : "M") + X(f[i]).toFixed(1) + " " + Y(v).toFixed(1);
          pen = true;
        });
        const p = svgEl("path", { d, class: "line", "clip-path": `url(#${clip})` });
        p.style.stroke = s.color;
        svg.append(p);
      });
      const cross = svgEl("line", { y1: m.t, y2: H - m.b, class: "cross", visibility: "hidden" });
      svg.append(cross);
      const old = plot.querySelector("svg");
      if (old) old.replaceWith(svg); else plot.prepend(svg);
      geo = { W, X, cross };

      svg.addEventListener("pointermove", (e) => {
        const r = svg.getBoundingClientRect();
        const px = ((e.clientX - r.left) / r.width) * W;
        const lf = x0 + ((px - m.l) / (W - m.l - m.r)) * (x1 - x0);
        let best = 0;
        f.forEach((v, i) => { if (v <= o.x[1] * 1.001 && Math.abs(Math.log(v) - lf) < Math.abs(Math.log(f[best]) - lf)) best = i; });
        show(best);
      });
      svg.addEventListener("pointerleave", hide);
      svg.addEventListener("blur", hide);
      svg.addEventListener("keydown", (e) => {
        if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
        e.preventDefault();
        const last = f.filter((v) => v <= o.x[1] * 1.001).length - 1;
        const from = active == null ? Math.round(last / 2) : active;
        show(Math.min(last, Math.max(0, from + (e.key === "ArrowRight" ? 1 : -1))));
      });
    }

    function show(i) {
      active = i;
      const x = geo.X(f[i]);
      geo.cross.setAttribute("x1", x);
      geo.cross.setAttribute("x2", x);
      geo.cross.setAttribute("visibility", "visible");
      tip.replaceChildren(el("div", "name", hz(f[i])));
      series.forEach((s) => {
        if (s.data[i] == null) return;
        const row = el("div");
        row.append(key(s.color), el("strong", "", s.data[i].toFixed(1) + " " + o.unit), document.createTextNode(" "), el("span", "name", s.name));
        tip.append(row);
      });
      tip.hidden = false;
      const left = x + 14 + tip.offsetWidth > plot.clientWidth ? x - 14 - tip.offsetWidth : x + 14;
      tip.style.left = Math.max(0, left) + "px";
    }
    function hide() {
      active = null;
      tip.hidden = true;
      if (geo) geo.cross.setAttribute("visibility", "hidden");
    }

    const det = el("details"), wrap = el("div", "scroll"), tbl = el("table");
    det.append(el("summary", "", "Show the values as a table"));
    const head = el("tr");
    head.append(el("th", "", "Frequency"));
    series.forEach((s) => head.append(el("th", "", s.name + " (" + o.unit + ")")));
    tbl.append(head);
    f.forEach((v, i) => {
      if (i % 4 || v > o.x[1] * 1.001) return;
      const tr = el("tr");
      tr.append(el("td", "", hz(v)));
      series.forEach((s) => tr.append(el("td", "", s.data[i] == null ? "–" : s.data[i].toFixed(1))));
      tbl.append(tr);
    });
    wrap.append(tbl);
    det.append(wrap);
    root.append(det);

    draw();
    let width = plot.clientWidth;
    new ResizeObserver(() => {
      if (plot.clientWidth === width) return;
      width = plot.clientWidth;
      hide();
      draw();
    }).observe(plot);
  }

  // Geyser page
  if (D.geyser) {
    const G = D.geyser, low = [20, 30, 40, 50, 70, 100, 150, 200, 300], lowSkip = [40, 70, 150];
    chart("bass", {
      f: G.f, x: [20, 300], y: [50, 90], step: 10, unit: "dB", unitTitle: "Level (dB)", ticks: low, skip: lowSkip,
      label: "Simulated bass response from 20 to 300 hertz at a listening level of 80 decibels, with and without EQ.",
      series: [
        { name: "With EQ", color: "var(--blue)", data: G.eq },
        { name: "Without EQ", color: "var(--muted)", data: G.raw }
      ]
    });
    chart("limits", {
      f: G.f, x: [20, 100], y: [70, 120], step: 10, unit: "dB", unitTitle: "Loudest level (dB)",
      ticks: [20, 25, 30, 40, 50, 60, 80, 100], skip: [25, 60],
      label: "Loudest clean level from 20 to 100 hertz for Geyser and two alternatives.",
      series: [
        { name: "Geyser", color: "var(--blue)", data: G.max },
        { name: "With two passive radiators, about 70% bigger", color: "var(--orange)", data: G.max_pr },
        { name: "With the cheaper Tang Band woofer", color: "var(--aqua)", data: G.max_w5 }
      ]
    });
    const mid = [20, 50, 100, 200, 500, 1000];
    chart("handover", {
      f: G.f, x: [20, 1000], y: [50, 90], step: 10, unit: "dB", unitTitle: "Level (dB)", ticks: mid, skip: [],
      label: "The woofer, the full-range driver and their sum from 20 to 1000 hertz, with the crossover at 280 hertz.",
      series: [
        { name: "Both together", color: "var(--muted)", data: G.sum },
        { name: "Woofer", color: "var(--blue)", data: G.woofer },
        { name: "Full range", color: "var(--orange)", data: G.fullrange }
      ]
    });
    chart("imp", {
      f: G.f, x: [20, 1000], y: [0, 30], step: 10, unit: "Ω", unitTitle: "Impedance (Ω)", ticks: mid, skip: [],
      label: "Impedance of one woofer coil and of the full-range driver from 20 to 1000 hertz.",
      series: [
        { name: "Woofer, each coil", color: "var(--blue)", data: G.z_coil },
        { name: "Full range", color: "var(--orange)", data: G.z_fullrange }
      ]
    });
    return;
  }

  const full = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
  const fullSkip = [50, 200, 500, 2000, 5000, 10000];
  chart("bass", {
    f: D.bass.f, x: [20, 300], y: [50, 100], step: 10, unit: "dB", unitTitle: "Level (dB)",
    ticks: [20, 30, 40, 50, 70, 100, 150, 200, 300], skip: [40, 70, 150],
    label: "Simulated bass response from 20 to 300 hertz for a sealed box, a ported box and a ported box with EQ.",
    series: [
      { name: "Ported", color: "var(--blue)", data: D.bass.ported },
      { name: "Ported with EQ", color: "var(--aqua)", data: D.bass.ported_eq },
      { name: "Sealed, same size", color: "var(--muted)", data: D.bass.sealed }
    ]
  });
  chart("raw", {
    f: D.raw.f, x: [20, 20000], y: [50, 100], step: 10, unit: "dB", unitTitle: "Level (dB)", ticks: full, skip: fullSkip,
    label: "Response of the woofer and the tweeter without a crossover from 20 hertz to 20 kilohertz.",
    series: [
      { name: "Woofer in the ported box", color: "var(--blue)", data: D.raw.woofer },
      { name: "Tweeter", color: "var(--orange)", data: D.raw.tweeter }
    ]
  });
  chart("imp", {
    f: D.impedance.f, x: [20, 20000], y: [0, 40], step: 10, unit: "Ω", unitTitle: "Impedance (Ω)", ticks: full, skip: fullSkip,
    label: "Impedance of the woofer in the ported box and of the tweeter from 20 hertz to 20 kilohertz.",
    series: [
      { name: "Woofer in the ported box", color: "var(--blue)", data: D.impedance.woofer },
      { name: "Tweeter", color: "var(--orange)", data: D.impedance.tweeter }
    ]
  });
})();
