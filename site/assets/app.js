/* AdScale page controller: wires inputs, KPIs, sensitivity table, SVG chart, CSV export, and shareable links. */
(function () {
  "use strict";
  var C = window.AdScaleCalc;
  var INDUSTRIES = window.ADSCALE_INDUSTRIES || [];
  var FIELDS = ["spend", "cpc", "cvr", "aov", "margin", "ltv", "fee", "profit"];
  var PARAM = { spend: "spend", cpc: "cpc", cvr: "cvr", aov: "aov", margin: "margin", ltv: "ltv", fee: "fee", profit: "profit", industry: "ind" };

  var form = document.getElementById("calcForm");
  if (!form || !C) return;

  var els = {};
  FIELDS.forEach(function (f) { els[f] = document.getElementById("in_" + f); });
  var industrySel = document.getElementById("in_industry");
  var pageIndustry = document.body.getAttribute("data-industry") || "";
  var sensMode = "cvr";

  function preset(key) {
    for (var i = 0; i < INDUSTRIES.length; i++) if (INDUSTRIES[i].key === key) return INDUSTRIES[i];
    return null;
  }

  function readInputs() {
    var r = {};
    FIELDS.forEach(function (f) { r[f] = els[f] ? els[f].value : 0; });
    return r;
  }

  function setInputs(vals) {
    FIELDS.forEach(function (f) {
      if (els[f] && vals[f] !== undefined && vals[f] !== null && vals[f] !== "") els[f].value = vals[f];
    });
  }

  /* ---------- formatting ---------- */
  var usd0 = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
  var usd2 = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", minimumFractionDigits: 2, maximumFractionDigits: 2 });
  var num0 = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
  var num1 = new Intl.NumberFormat("en-US", { maximumFractionDigits: 1 });

  function money(v) {
    if (v === null || !Number.isFinite(v)) return "n/a";
    var s = Math.abs(v) >= 100 ? usd0.format(Math.abs(v)) : usd2.format(Math.abs(v));
    return (v < 0 ? "-" : "") + s;
  }
  function moneyShort(v) {
    if (v === null || !Number.isFinite(v)) return "n/a";
    var a = Math.abs(v), s;
    if (a >= 1e6) s = "$" + (a / 1e6).toFixed(1) + "M";
    else if (a >= 1e3) s = "$" + (a / 1e3).toFixed(1) + "k";
    else s = "$" + a.toFixed(0);
    return (v < 0 ? "-" : "") + s;
  }
  function ratio(v) { return v === null || !Number.isFinite(v) ? "n/a" : v.toFixed(2) + "x"; }
  function count(v) { return v === null || !Number.isFinite(v) ? "n/a" : (v >= 100 ? num0.format(v) : num1.format(v)); }
  function pct(v) { return v === null || !Number.isFinite(v) ? "n/a" : (v * 100).toFixed(1) + "%"; }
  function round2(v) { return v === null || !Number.isFinite(v) ? "" : Math.round(v * 100) / 100; }

  function setText(id, text) { var e = document.getElementById(id); if (e) e.textContent = text; }

  /* ---------- URL state ---------- */
  function loadFromUrl() {
    var q = new URLSearchParams(window.location.search);
    var found = false, vals = {};
    FIELDS.forEach(function (f) {
      var v = q.get(PARAM[f]);
      if (v !== null && v !== "" && Number.isFinite(parseFloat(v))) { vals[f] = parseFloat(v); found = true; }
    });
    var ind = q.get(PARAM.industry);
    return { found: found, vals: vals, industry: ind };
  }

  function shareUrl() {
    var u = new URL(window.location.href);
    u.search = "";
    u.hash = "";
    var r = readInputs();
    FIELDS.forEach(function (f) {
      if (r[f] !== "" && Number.isFinite(parseFloat(r[f]))) u.searchParams.set(PARAM[f], String(parseFloat(r[f])));
    });
    if (industrySel && industrySel.value && industrySel.value !== "custom") u.searchParams.set(PARAM.industry, industrySel.value);
    return u.toString();
  }

  /* ---------- render ---------- */
  function renderKpis(r) {
    setText("k_revenue", money(r.revenue));
    setText("k_firstRevenue", money(r.firstRevenue));
    setText("k_profit", money(r.netProfit));
    setText("k_roas", ratio(r.roas));
    setText("k_beRoas", ratio(r.beRoas));
    setText("k_targetRoas", ratio(r.targetRoas));
    setText("k_cac", money(r.cac));
    setText("k_mediaCac", money(r.mediaCac));
    setText("k_ltvcac", ratio(r.ltvCac));
    setText("k_clicks", count(r.clicks));
    setText("k_customers", count(r.customers));
    setText("k_contribution", money(r.contribution));
    setText("k_mer", ratio(r.mer));

    var profitEl = document.getElementById("k_profit");
    if (profitEl) {
      profitEl.classList.toggle("neg", r.netProfit < 0);
      profitEl.classList.toggle("pos", r.netProfit >= 0);
    }

    var verdict = document.getElementById("verdict");
    if (verdict) {
      var cls = "warn", msg;
      if (r.inputs.spend <= 0) {
        msg = "Enter a monthly ad spend above zero to see a forecast.";
      } else if (r.inputs.cpc <= 0) {
        msg = "Enter a cost per click above zero to estimate clicks.";
      } else if (r.roas !== null && r.beRoas !== null && r.roas < r.beRoas) {
        cls = "bad";
        msg = "Below break-even. Your " + ratio(r.roas) + " ROAS is under the " + ratio(r.beRoas) +
          " needed to cover product costs, ad spend, and fees. Net result: " + money(r.netProfit) + " per month.";
      } else if (r.targetRoas !== null && r.roas !== null && r.roas < r.targetRoas) {
        msg = "Profitable but short of your goal. ROAS is " + ratio(r.roas) + ", above the " + ratio(r.beRoas) +
          " break-even but below the " + ratio(r.targetRoas) + " target for a " + pct(r.inputs.profit) + " net profit margin.";
      } else if (r.roas !== null && r.beRoas !== null) {
        cls = "good";
        msg = "On target. Your " + ratio(r.roas) + " ROAS clears both break-even (" + ratio(r.beRoas) + ")" +
          (r.targetRoas !== null ? " and your target (" + ratio(r.targetRoas) + ")" : "") +
          ". Estimated net profit: " + money(r.netProfit) + " per month.";
      } else {
        msg = "Break-even ROAS cannot be calculated with a zero gross margin.";
      }
      if (r.targetRoas === null && r.inputs.profit > 0 && r.inputs.margin > 0 && r.inputs.profit >= r.inputs.margin) {
        msg += " A " + pct(r.inputs.profit) + " net profit target is not reachable because gross margin is " + pct(r.inputs.margin) + ".";
      }
      verdict.className = "verdict " + cls;
      verdict.textContent = msg;
    }
  }

  function variedLabel(mode, row) {
    if (mode === "cvr") return round2(row.varied) + "%";
    if (mode === "cpc") return money(row.varied);
    return money(row.varied) + " (" + row.factor + "x" + (row.factor === 1 ? ", current" : "") + ")";
  }

  function renderSensitivity(raw) {
    var rows = C.sensitivity(raw, sensMode);
    var tbody = document.querySelector("#sensTable tbody");
    var head = document.getElementById("sensHead");
    if (head) head.textContent = sensMode === "cvr" ? "Conversion rate" : sensMode === "cpc" ? "Cost per click" : "Monthly ad spend";
    if (tbody) {
      tbody.innerHTML = "";
      rows.forEach(function (row) {
        var tr = document.createElement("tr");
        if (row.factor === 1) tr.className = "current";
        var cells = [
          variedLabel(sensMode, row) + (row.factor === 1 && sensMode !== "budget" ? " (current)" : ""),
          count(row.customers),
          money(row.revenue),
          money(row.netProfit),
          ratio(row.roas),
          money(row.cac)
        ];
        cells.forEach(function (c, i) {
          var td = document.createElement("td");
          td.textContent = c;
          if (i === 3) td.className = row.netProfit < 0 ? "neg" : "pos";
          tr.appendChild(td);
        });
        tbody.appendChild(tr);
      });
    }
    drawChart(rows, sensMode);
  }

  /* Clean inline SVG: net profit bars (left axis) and ROAS line (right axis). */
  function drawChart(rows, mode) {
    var svg = document.getElementById("sensChart");
    if (!svg) return;
    var W = 720, H = 340, L = 78, R = 70, T = 28, B = 64;
    var pw = W - L - R, ph = H - T - B;
    var profits = rows.map(function (r) { return r.netProfit; });
    var roases = rows.map(function (r) { return r.roas || 0; });
    var pMax = Math.max.apply(null, profits.concat([0]));
    var pMin = Math.min.apply(null, profits.concat([0]));
    if (pMax === pMin) pMax = pMin + 1;
    var pad = (pMax - pMin) * 0.12;
    pMax += pad; if (pMin < 0) pMin -= pad;
    var rMax = Math.max.apply(null, roases.concat([0.1])) * 1.2;

    function yP(v) { return T + (pMax - v) / (pMax - pMin) * ph; }
    function yR(v) { return T + (1 - v / rMax) * ph; }

    var n = rows.length;
    var slot = pw / n;
    var bw = Math.min(64, slot * 0.5);
    var out = [];
    out.push('<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="transparent"/>');

    var ticks = 5;
    for (var i = 0; i <= ticks; i++) {
      var v = pMin + (pMax - pMin) * i / ticks;
      var y = yP(v);
      out.push('<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y.toFixed(1) + '" y2="' + y.toFixed(1) + '" class="grid"/>');
      out.push('<text x="' + (L - 10) + '" y="' + (y + 4).toFixed(1) + '" class="axis" text-anchor="end">' + moneyShort(v) + "</text>");
      var rv = rMax * i / ticks;
      out.push('<text x="' + (W - R + 10) + '" y="' + (y + 4).toFixed(1) + '" class="axis axis-r" text-anchor="start">' + rv.toFixed(1) + "x</text>");
    }
    var y0 = yP(0);
    out.push('<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y0.toFixed(1) + '" y2="' + y0.toFixed(1) + '" class="zero"/>');

    var pts = [];
    rows.forEach(function (row, idx) {
      var cx = L + slot * idx + slot / 2;
      var yv = yP(row.netProfit);
      var top = Math.min(yv, y0), h = Math.abs(yv - y0);
      var cls = row.netProfit < 0 ? "bar neg" : "bar";
      if (row.factor === 1) cls += " current";
      out.push('<rect x="' + (cx - bw / 2).toFixed(1) + '" y="' + top.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + Math.max(h, 1).toFixed(1) + '" rx="4" class="' + cls + '"><title>Net profit ' + money(row.netProfit) + "</title></rect>");
      // Value labels always sit above the zero line for negative bars' top edge, so they never collide with x labels.
      var ly = top - 6;
      if (row.netProfit < 0 && row.roas !== null) ly = Math.min(ly, yR(row.roas) - 12);
      out.push('<text x="' + cx.toFixed(1) + '" y="' + ly.toFixed(1) + '" class="barlabel" text-anchor="middle">' + moneyShort(row.netProfit) + "</text>");
      out.push('<text x="' + cx.toFixed(1) + '" y="' + (H - B + 24) + '" class="axis" text-anchor="middle">' + variedLabel(mode, row) + "</text>");
      if (row.factor === 1) out.push('<text x="' + cx.toFixed(1) + '" y="' + (H - B + 42) + '" class="axis current-tag" text-anchor="middle">current</text>');
      pts.push([cx, yR(row.roas || 0), row.roas]);
    });

    out.push('<polyline points="' + pts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" ") + '" class="line"/>');
    pts.forEach(function (p) {
      out.push('<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="5" class="dot"><title>ROAS ' + ratio(p[2]) + "</title></circle>");
    });

    var xTitle = mode === "cvr" ? "Landing page conversion rate" : mode === "cpc" ? "Cost per click" : "Monthly ad spend tier";
    out.push('<text x="' + (L + pw / 2) + '" y="' + (H - 4) + '" class="axis-title" text-anchor="middle">' + xTitle + "</text>");
    out.push('<text transform="translate(16,' + (T + ph / 2) + ') rotate(-90)" class="axis-title" text-anchor="middle">Net ad profit</text>');
    out.push('<text transform="translate(' + (W - 12) + "," + (T + ph / 2) + ') rotate(90)" class="axis-title axis-r" text-anchor="middle">ROAS</text>');

    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.innerHTML = out.join("");
  }

  /* ---------- CSV export ---------- */
  function buildCsv(raw) {
    var r = C.compute(raw);
    var ind = industrySel && industrySel.value ? preset(industrySel.value) : null;
    var rows = [
      ["AdScale ROAS, CAC & Ad-Spend Profit Forecast"],
      ["Generated", (function () { var d = new Date(); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); })()],
      ["Shareable link", shareUrl()],
      [],
      ["Inputs", "Value"],
      ["Industry baseline", ind ? ind.name : "Custom"],
      ["Monthly ad spend ($)", r.inputs.spend],
      ["Cost per click ($)", r.inputs.cpc],
      ["Landing page conversion rate (%)", round2(r.inputs.cvr * 100)],
      ["Average order / customer value ($)", r.inputs.aov],
      ["Gross margin (%)", round2(r.inputs.margin * 100)],
      ["Repeat purchase / LTV multiplier", r.inputs.ltv],
      ["Fixed agency / creative fee ($)", r.inputs.fee],
      ["Desired net profit margin (%)", round2(r.inputs.profit * 100)],
      [],
      ["Results", "Value"],
      ["Monthly clicks", round2(r.clicks)],
      ["New customers per month", round2(r.customers)],
      ["Customer lifetime value ($)", round2(r.ltvValue)],
      ["Projected first-order revenue ($)", round2(r.firstRevenue)],
      ["Projected lifetime revenue ($)", round2(r.revenue)],
      ["Gross profit after COGS ($)", round2(r.grossProfit)],
      ["Total marketing cost, ads + fees ($)", round2(r.totalCost)],
      ["Net ad profit ($)", round2(r.netProfit)],
      ["Projected ROAS", round2(r.roas)],
      ["First-order ROAS", round2(r.firstRoas)],
      ["MER (revenue / ads + fees)", round2(r.mer)],
      ["Break-even ROAS", round2(r.beRoas)],
      ["Target ROAS for desired profit margin", round2(r.targetRoas)],
      ["CAC incl. fees ($)", round2(r.cac)],
      ["Media-only CAC ($)", round2(r.mediaCac)],
      ["LTV:CAC ratio", round2(r.ltvCac)],
      ["Contribution margin per customer ($)", round2(r.contribution)],
      []
    ];
    [["cvr", "Conversion rate sensitivity"], ["cpc", "CPC sensitivity"], ["budget", "Budget scaling"]].forEach(function (m) {
      rows.push([m[1]]);
      rows.push(["Scenario", m[0] === "cvr" ? "Conversion rate (%)" : m[0] === "cpc" ? "CPC ($)" : "Ad spend ($)", "Customers", "Lifetime revenue ($)", "Net ad profit ($)", "ROAS", "CAC ($)"]);
      C.sensitivity(raw, m[0]).forEach(function (s) {
        rows.push([s.factor + "x" + (s.factor === 1 ? " (current)" : ""), round2(s.varied), round2(s.customers), round2(s.revenue), round2(s.netProfit), round2(s.roas), round2(s.cac)]);
      });
      rows.push([]);
    });
    rows.push(["Illustrative planning model. Replace baselines with your own ad account data."]);
    return "\uFEFF" + C.csvRows(rows);
  }

  function downloadCsv() {
    var blob = new Blob([buildCsv(readInputs())], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "adscale-roas-forecast.csv";
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    flash("csvStatus", "CSV downloaded");
  }

  function flash(id, msg) {
    var e = document.getElementById(id);
    if (!e) return;
    e.textContent = msg;
    clearTimeout(e._t);
    e._t = setTimeout(function () { e.textContent = ""; }, 3000);
  }

  function copyShare() {
    var url = shareUrl();
    var done = function () { flash("shareStatus", "Link copied"); };
    var fallback = function () {
      var ta = document.createElement("textarea");
      ta.value = url; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); done(); } catch (e) { window.prompt("Copy this link:", url); }
      ta.remove();
    };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(url).then(done, fallback);
    else fallback();
  }

  /* ---------- orchestration ---------- */
  function update() {
    var raw = readInputs();
    renderKpis(C.compute(raw));
    renderSensitivity(raw);
  }

  function applyPreset(key, keepOthers) {
    var p = preset(key);
    if (!p) return;
    var vals = {};
    if (keepOthers) { vals.cpc = p.inputs.cpc; vals.cvr = p.inputs.cvr; }
    else vals = p.inputs;
    setInputs(vals);
    var note = document.getElementById("presetNote");
    if (note) note.textContent = p.name + " baseline loaded. These are illustrative starting values; overwrite them with your own ad account metrics.";
    var vl = document.getElementById("aovLabel");
    if (vl) vl.textContent = p.valueLabel + " ($)";
  }

  var urlState = loadFromUrl();
  var startIndustry = urlState.industry && preset(urlState.industry) ? urlState.industry : pageIndustry;
  if (industrySel && startIndustry && preset(startIndustry)) industrySel.value = startIndustry;
  if (!urlState.found && startIndustry) applyPreset(startIndustry, false);
  if (urlState.found) setInputs(urlState.vals);
  if (startIndustry) {
    var p0 = preset(startIndustry);
    var vl0 = document.getElementById("aovLabel");
    if (p0 && vl0) vl0.textContent = p0.valueLabel + " ($)";
  }

  FIELDS.forEach(function (f) { if (els[f]) els[f].addEventListener("input", update); });
  if (industrySel) industrySel.addEventListener("change", function () {
    if (industrySel.value === "custom") {
      var note = document.getElementById("presetNote");
      if (note) note.textContent = "Custom inputs. Enter the numbers from your own ad account.";
      update();
      return;
    }
    applyPreset(industrySel.value, false); update();
  });
  FIELDS.forEach(function (f) {
    if (!els[f] || !industrySel) return;
    els[f].addEventListener("input", function () {
      if (industrySel.value !== "custom") {
        industrySel.value = "custom";
        var note = document.getElementById("presetNote");
        if (note) note.textContent = "Custom inputs. You edited a baseline value; the forecast uses your numbers.";
      }
    });
  });

  Array.prototype.forEach.call(document.querySelectorAll("[data-sens]"), function (btn) {
    btn.addEventListener("click", function () {
      sensMode = btn.getAttribute("data-sens");
      Array.prototype.forEach.call(document.querySelectorAll("[data-sens]"), function (b) {
        var on = b === btn;
        b.classList.toggle("active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      renderSensitivity(readInputs());
    });
  });

  var csvBtn = document.getElementById("exportCsvBtn");
  if (csvBtn) csvBtn.addEventListener("click", downloadCsv);
  var csvBtn2 = document.getElementById("exportCsvBtn2");
  if (csvBtn2) csvBtn2.addEventListener("click", downloadCsv);
  var shareBtn = document.getElementById("shareBtn");
  if (shareBtn) shareBtn.addEventListener("click", copyShare);

  form.addEventListener("submit", function (e) { e.preventDefault(); update(); });
  update();
})();
