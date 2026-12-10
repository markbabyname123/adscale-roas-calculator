/* AdScale calculation engine. Pure functions, no DOM access, so the same math runs in the page and in tests. */
(function (root) {
  "use strict";

  function n(v, fallback) {
    var x = typeof v === "number" ? v : parseFloat(v);
    return Number.isFinite(x) ? x : (fallback || 0);
  }

  function clamp(x, lo, hi) {
    return Math.min(hi, Math.max(lo, x));
  }

  /* Normalizes raw inputs (percent fields are in percent units, e.g. 2.6 = 2.6%). */
  function normalize(raw) {
    return {
      spend: Math.max(0, n(raw.spend)),
      cpc: Math.max(0, n(raw.cpc)),
      cvr: clamp(n(raw.cvr), 0, 100) / 100,
      aov: Math.max(0, n(raw.aov)),
      margin: clamp(n(raw.margin), 0, 100) / 100,
      ltv: Math.max(0, n(raw.ltv, 1)),
      fee: Math.max(0, n(raw.fee)),
      profit: clamp(n(raw.profit), 0, 100) / 100
    };
  }

  /*
    spend   monthly media spend paid to ad platforms
    cpc     cost per click
    cvr     click-to-customer conversion rate (decimal)
    aov     revenue per first order / customer
    margin  gross margin after cost of goods or delivery (decimal)
    ltv     lifetime multiplier on first-order value (1 = no repeat revenue)
    fee     fixed monthly agency, creative, and tool fees
    profit  desired net profit as a share of revenue (decimal)

    clicks            = spend / cpc
    customers         = clicks * cvr
    firstRevenue      = customers * aov
    revenue (LTV)     = customers * aov * ltv
    media CAC         = spend / customers            (platform spend only)
    CAC (blended)     = (spend + fee) / customers    (includes fixed marketing fees)
    ROAS              = revenue / spend              (platform-attributed return)
    MER               = revenue / (spend + fee)      (return on all marketing cost)
    break-even ROAS   = (spend + fee) / (spend * margin)
    target ROAS       = (spend + fee) / (spend * (margin - profit))
    net profit        = revenue * margin - spend - fee
    contribution / customer = aov * ltv * margin - CAC
  */
  function compute(raw) {
    var p = normalize(raw);
    var clicks = p.cpc > 0 ? p.spend / p.cpc : 0;
    var customers = clicks * p.cvr;
    var ltvValue = p.aov * p.ltv;
    var firstRevenue = customers * p.aov;
    var revenue = customers * ltvValue;
    var totalCost = p.spend + p.fee;
    var grossProfit = revenue * p.margin;
    var netProfit = grossProfit - totalCost;

    var mediaCac = customers > 0 ? p.spend / customers : null;
    var cac = customers > 0 ? totalCost / customers : null;
    var roas = p.spend > 0 ? revenue / p.spend : null;
    var firstRoas = p.spend > 0 ? firstRevenue / p.spend : null;
    var mer = totalCost > 0 ? revenue / totalCost : null;
    var beRoas = p.spend > 0 && p.margin > 0 ? totalCost / (p.spend * p.margin) : null;
    var beMer = p.margin > 0 ? 1 / p.margin : null;
    var headroom = p.margin - p.profit;
    var targetRoas = p.spend > 0 && headroom > 0 ? totalCost / (p.spend * headroom) : null;
    var ltvCac = cac && cac > 0 ? ltvValue / cac : null;
    var contribution = cac !== null ? ltvValue * p.margin - cac : null;
    var maxCac = ltvValue * p.margin;
    var netMargin = revenue > 0 ? netProfit / revenue : null;

    return {
      inputs: p,
      clicks: clicks,
      customers: customers,
      ltvValue: ltvValue,
      firstRevenue: firstRevenue,
      revenue: revenue,
      totalCost: totalCost,
      grossProfit: grossProfit,
      netProfit: netProfit,
      mediaCac: mediaCac,
      cac: cac,
      roas: roas,
      firstRoas: firstRoas,
      mer: mer,
      beRoas: beRoas,
      beMer: beMer,
      targetRoas: targetRoas,
      ltvCac: ltvCac,
      contribution: contribution,
      maxCac: maxCac,
      netMargin: netMargin
    };
  }

  /* Sensitivity across a variable: mode is "cvr", "cpc", or "budget". */
  function sensitivity(raw, mode, factors) {
    var base = normalize(raw);
    var fs = factors || (mode === "budget" ? [0.5, 1, 2, 3] : [0.5, 0.75, 1, 1.25, 1.5]);
    return fs.map(function (f) {
      var r = {
        spend: base.spend, cpc: base.cpc, cvr: base.cvr * 100, aov: base.aov,
        margin: base.margin * 100, ltv: base.ltv, fee: base.fee, profit: base.profit * 100
      };
      var label;
      if (mode === "cvr") { r.cvr = base.cvr * 100 * f; label = r.cvr; }
      else if (mode === "cpc") { r.cpc = base.cpc * f; label = r.cpc; }
      else { r.spend = base.spend * f; label = r.spend; }
      var out = compute(r);
      out.factor = f;
      out.varied = label;
      return out;
    });
  }

  function csvCell(v) {
    var s = v === null || v === undefined ? "" : String(v);
    if (/[",\r\n]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function csvRows(rows) {
    return rows.map(function (r) { return r.map(csvCell).join(","); }).join("\r\n") + "\r\n";
  }

  var api = { normalize: normalize, compute: compute, sensitivity: sensitivity, csvCell: csvCell, csvRows: csvRows };
  root.AdScaleCalc = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
