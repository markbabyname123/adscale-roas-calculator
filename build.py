#!/usr/bin/env python3
"""Builds the static AdScale site into ./site. All copy is original."""
import html
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")
BASE = "https://adscale-roas-calculator.pages.dev"

industries = json.loads(subprocess.check_output(
    ["node", "-e", "console.log(JSON.stringify(require('./site/assets/industries.js')))"], cwd=ROOT))

E = html.escape


def logo_svg():
    return ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">'
            '<path d="M4 17l5-6 4 3 7-9" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M15 5h5v5" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')


FORMULAS = [
    ("Return on ad spend (ROAS)", "ROAS = Revenue attributed to ads / Ad spend",
     "ROAS tells you how many dollars of revenue come back for each dollar paid to the ad platform. This calculator uses lifetime revenue from the customers acquired that month, so repeat purchases are included through the LTV multiplier. First-order ROAS is shown in the CSV export if you want the stricter view."),
    ("Break-even ROAS", "Break-even ROAS = (Ad spend + Fixed fees) / (Ad spend x Gross margin)",
     "Break-even ROAS is the lowest ROAS at which a campaign neither makes nor loses money after cost of goods and fixed marketing costs. With no fixed fees it simplifies to 1 / gross margin, so a 50% margin needs a 2.0x ROAS and a 25% margin needs 4.0x."),
    ("Customer acquisition cost (CAC)", "CAC = (Ad spend + Fixed fees) / New customers",
     "CAC is the full cost of winning one new customer. Counting agency retainers, creative production, and software alongside media spend gives a blended CAC that is more honest than platform-only numbers. The media-only CAC is listed separately under the CAC tile."),
    ("Marketing efficiency ratio (MER)", "MER = Total revenue / Total marketing cost",
     "MER compares all revenue, from every channel, with all marketing spend. When the only revenue in the model comes from paid ads and the only cost is ad spend, MER and ROAS are the same number. Once fees are added, MER here equals revenue divided by ad spend plus fees."),
    ("LTV to CAC ratio", "LTV:CAC = (Average order value x LTV multiplier) / CAC",
     "LTV:CAC shows how much lifetime gross value a customer brings relative to what it cost to acquire them. Many operators treat 3:1 on a gross-profit basis as healthy, but the right threshold depends on payback period and cash flow."),
    ("Target ROAS for a desired profit margin", "Target ROAS = (Ad spend + Fixed fees) / (Ad spend x (Gross margin - Desired net profit margin))",
     "Break-even is rarely the goal. Set the net profit margin you want to keep from revenue, and the target ROAS shows what the campaign must return to hit it. If the desired profit margin is equal to or higher than the gross margin, no ROAS can reach it."),
    ("Net ad profit", "Net ad profit = Lifetime revenue x Gross margin - Ad spend - Fixed fees",
     "Net ad profit is what remains after product or delivery costs, media spend, and fixed marketing fees. It is the number that tells a founder whether scaling the budget adds cash or burns it."),
    ("Contribution margin per customer", "Contribution per customer = Customer lifetime value x Gross margin - CAC",
     "This is the profit left from one acquired customer after covering both the cost of delivering the product and the cost of acquiring them."),
]

FAQ = [
    ("What is a good ROAS?",
     "A good ROAS is any ROAS above your break-even ROAS, which depends on your gross margin. A business with a 70% margin breaks even near 1.4x, while a business with a 25% margin needs 4.0x. Compare your projected ROAS with the break-even and target ROAS shown in the results panel instead of using a single industry rule of thumb."),
    ("How do I calculate break-even ROAS?",
     "Divide 1 by your gross margin as a decimal. If you also pay fixed agency, creative, or software fees, use (ad spend + fixed fees) / (ad spend x gross margin). For example, $5,000 in ad spend, $500 in fees, and a 60% margin give a break-even ROAS of 5,500 / 3,000 = 1.83x."),
    ("How is CAC different from cost per lead?",
     "Cost per lead divides spend by the number of leads. CAC divides spend by the number of paying customers. If only one in five leads becomes a customer, CAC is five times the cost per lead. Enter the click-to-customer conversion rate to get CAC directly."),
    ("What is the difference between ROAS and MER?",
     "ROAS usually measures revenue attributed to a specific ad or campaign against that campaign's spend. MER, the marketing efficiency ratio, measures total revenue against total marketing spend across all channels. MER is useful when attribution is messy, for example after privacy changes on mobile."),
    ("What does the LTV multiplier do?",
     "The LTV multiplier converts first-order value into lifetime value. A multiplier of 1 means customers buy once. A multiplier of 2 means the average customer spends twice their first order over their lifetime. Revenue, ROAS, and LTV:CAC in the results use the lifetime value."),
    ("Are the industry presets real benchmarks?",
     "No. The presets are illustrative starting baselines with rounded example values, included so you can see how the calculator behaves for different business models. Replace every field with figures from your own ad account, store, or CRM for a forecast you can rely on."),
    ("Can I share a forecast with my team?",
     "Yes. The Copy shareable link button creates a URL that stores your current inputs in the query string. Anyone who opens it sees the same forecast, and the Download CSV button exports inputs, results, and all sensitivity scenarios."),
    ("Is this calculator free?",
     "Yes. It runs entirely in your browser, needs no account, and does not send your inputs to a server."),
]

INDUSTRY_CONTENT = {
    "ecommerce": {
        "title": "E-Commerce ROAS Calculator: DTC Ad Spend, CAC & Profit | AdScale",
        "desc": "Plan e-commerce and DTC ad spend with a free ROAS, CAC, and net profit calculator that includes repeat purchases, gross margin, and agency fees.",
        "h1": "E-Commerce & DTC ROAS, CAC and Profit Calculator",
        "sections": [
            ("Why first-order ROAS misleads online stores",
             "Many DTC brands lose money on the first order and earn it back on the second and third. If you judge a campaign only by first-order return, you may cut ads that are actually building a profitable customer base. Set the repeat purchase multiplier to the average number of orders a customer places, and the results show lifetime revenue, lifetime ROAS, and LTV:CAC."),
            ("Margin after product, shipping, and payment costs",
             "Gross margin for an online store should be what remains after product cost, fulfillment, shipping subsidies, payment processing, and returns. Using a margin that ignores these costs makes break-even ROAS look easier than it really is."),
        ],
        "faq": [
            ("Should e-commerce ROAS include repeat purchases?",
             "Report both. First-order ROAS shows how quickly ads pay back, while lifetime ROAS shows whether customers become profitable over time. The CSV export includes first-order revenue and ROAS next to the lifetime figures."),
        ],
    },
    "realestate": {
        "title": "Real Estate & Mortgage ROAS and Cost per Client Calculator | AdScale",
        "desc": "Estimate cost per closed client, ROAS, and profit for real estate and mortgage advertising with this free calculator.",
        "h1": "Real Estate & Mortgage Advertising ROAS and CAC Calculator",
        "sections": [
            ("From clicks to closed clients",
             "Real estate and mortgage funnels have several steps: click, inquiry, appointment, and closing. The conversion rate in this calculator is the share of clicks that become closed clients. If you know your click-to-lead rate and your lead-to-close rate, multiply them together to get that number."),
            ("Commission and fee as customer value",
             "Use the net commission or origination revenue you keep per closed client, after splits with brokerages or referral partners. That keeps the gross margin and profit figures realistic."),
        ],
        "faq": [
            ("How do I handle long sales cycles in real estate?",
             "Leads generated this month may close months later. Treat the monthly result as the eventual value of this month's leads, and remember that cash arrives later than the ad spend."),
        ],
    },
    "legal": {
        "title": "Law Firm ROAS & Cost per Signed Case Calculator | AdScale",
        "desc": "Model legal advertising spend, cost per signed client, break-even ROAS, and net profit with a free law firm marketing calculator.",
        "h1": "Legal Services ROAS, Cost per Signed Client and Profit Calculator",
        "sections": [
            ("Expensive clicks need strong intake",
             "Legal search ads are costly, so the intake process often decides whether a campaign is profitable. A small lift in the share of clicks that become signed clients can move a firm from a loss to a healthy margin. Use the conversion rate sensitivity view to see how much that lift is worth."),
            ("Signed clients, not form fills",
             "Enter the conversion rate from ad click to signed client, and use the average fee collected per signed matter as the customer value. If you are paid on contingency, use the average fee you expect to collect per resolved case, adjusted for cases that do not recover."),
        ],
        "faq": [
            ("How should contingency fee firms estimate customer value?",
             "Use the average fee collected per signed case across all cases, including those that resolve for nothing. That average is the right customer value for acquisition planning."),
        ],
    },
    "saas": {
        "title": "SaaS CAC & ROAS Calculator: LTV:CAC and Payback | AdScale",
        "desc": "Calculate SaaS customer acquisition cost, LTV:CAC ratio, ROAS, and net profit from paid campaigns with this free B2B SaaS calculator.",
        "h1": "B2B SaaS & Tech Paid Acquisition: CAC, LTV:CAC and ROAS Calculator",
        "sections": [
            ("Subscription revenue changes the math",
             "A SaaS customer may cost more to acquire than the first month of subscription brings in. The LTV multiplier lets you model renewals and expansion, so you can see whether paid acquisition pays back over the customer lifetime."),
            ("Gross margin in software",
             "Software gross margin is usually high, but hosting, support, and payment fees still reduce it. Use the margin after those costs so contribution per customer reflects reality."),
        ],
        "faq": [
            ("What LTV:CAC ratio should a SaaS company aim for?",
             "A common planning heuristic is around 3:1 on a gross-profit basis, but it depends on how long it takes to recover CAC. Check contribution margin per customer in the results to see the profit left after acquisition."),
        ],
    },
    "finance": {
        "title": "Finance & Insurance Marketing ROAS and CAC Calculator | AdScale",
        "desc": "Forecast cost per policy or account, ROAS, renewals, and net profit for finance and insurance advertising with a free calculator.",
        "h1": "Finance & Insurance ROAS, Cost per Policy and Profit Calculator",
        "sections": [
            ("Renewals drive lifetime value",
             "Insurance policies and financial accounts often generate revenue for several years. Set the LTV multiplier to the average number of years or terms a customer stays, and use the gross margin after claims, commissions paid out, and servicing costs."),
            ("Compliance and creative costs",
             "Regulated marketing often needs review and specialized creative. Add those costs to the fixed agency and creative fee so CAC includes them."),
        ],
        "faq": [
            ("Should I use premium or commission as customer value?",
             "Use the revenue your business actually keeps, such as commission income for an agency or broker, rather than the gross premium paid by the customer."),
        ],
    },
    "local": {
        "title": "Local Home Services ROAS & Cost per Job Calculator | AdScale",
        "desc": "Estimate cost per booked job, ROAS, and profit for local home service ads such as plumbing, HVAC, roofing, and cleaning.",
        "h1": "Local Home Services ROAS, Cost per Booked Job and Profit Calculator",
        "sections": [
            ("Calls and quote forms convert well",
             "Local service ads and search campaigns often bring high-intent visitors who call or request a quote. The conversion rate here is the share of clicks that become booked jobs, so include missed calls and quotes that never turn into work."),
            ("Job value and repeat customers",
             "Use the average ticket for a booked job. Maintenance plans and seasonal repeat visits can be modeled with the repeat purchase multiplier."),
        ],
        "faq": [
            ("How do I include call tracking or software costs?",
             "Add monthly call tracking, CRM, and scheduling software costs to the fixed agency and creative fee field."),
        ],
    },
    "healthcare": {
        "title": "Healthcare & Dental Patient Acquisition Cost and ROAS Calculator | AdScale",
        "desc": "Calculate cost per new patient, patient lifetime value, ROAS, and profit for dental and healthcare advertising with a free calculator.",
        "h1": "Healthcare & Dental New Patient Acquisition and ROAS Calculator",
        "sections": [
            ("Patient lifetime value matters",
             "A new dental or medical patient often returns for cleanings, follow-ups, and treatment plans over several years. The LTV multiplier lets you reflect that, which can justify a higher acquisition cost than a single visit would."),
            ("Margin after clinical costs",
             "Use the margin after lab fees, supplies, and clinician time tied to treatment so contribution per patient is realistic."),
        ],
        "faq": [
            ("What is a good cost per new patient?",
             "It depends on patient lifetime value and margin. The contribution margin per customer tile shows what is left from each new patient after acquisition cost, which is a better guide than a fixed benchmark."),
        ],
    },
    "education": {
        "title": "Online Course & Education ROAS and CAC Calculator | AdScale",
        "desc": "Forecast enrollment cost, ROAS, and profit for online courses, tutoring, and education advertising with a free calculator.",
        "h1": "Education & Online Course ROAS, Cost per Enrollment and Profit Calculator",
        "sections": [
            ("High margins, longer consideration",
             "Digital courses have low delivery costs, so gross margins are often high and break-even ROAS is relatively low. However, prospective students may need several touches before enrolling, so compare your conversion rate over a realistic attribution window."),
            ("Upsells and follow-on programs",
             "If students often buy a second course, coaching, or a membership, include that in the LTV multiplier."),
        ],
        "faq": [
            ("How do refunds affect the forecast?",
             "Reduce the average course price by your refund rate, or lower the gross margin, so projected revenue reflects completed sales."),
        ],
    },
}


def head(title, desc, path, extra_ld):
    url = BASE + path
    ld = json.dumps(extra_ld, ensure_ascii=False, indent=1)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0f1b2d">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AdScale">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-image.svg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{BASE}/og-image.svg">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/styles.css">
<script type="application/ld+json">
{ld}
</script>
</head>
"""


def header(industry=None):
    crumbs = ""
    if industry:
        crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Calculator</a> / <a href="/#industries">Industry baselines</a> / <span>{E(industry["name"])}</span></nav>'
    return f"""<a class="skip" href="#calculator">Skip to calculator</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/"><span class="mark">{logo_svg()}</span>AdScale</a>
    <nav class="nav" aria-label="Main">
      <a href="#calculator">Calculator</a>
      <a href="#sensitivity">Sensitivity</a>
      <a href="#formulas">Formulas</a>
      <a href="#faq">FAQ</a>
      <a href="#industries">Industries</a>
    </nav>
  </div>
</header>
"""


def hero(industry=None):
    if industry:
        eyebrow = f'{E(industry["name"])} baseline'
        h1 = INDUSTRY_CONTENT[industry["key"]]["h1"]
        p = industry["blurb"] + " The values below are illustrative starting baselines; overwrite them with your own ad account metrics."
        crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Calculator</a> / <a href="/#industries">Industry baselines</a> / <span>{E(industry["name"])}</span></nav>'
    else:
        eyebrow = "Free ROAS, CAC &amp; ad-spend profit calculator"
        h1 = "See the real profit behind your ad spend"
        p = ("Enter your monthly budget, cost per click, conversion rate, order value, and margin. AdScale instantly projects revenue, net profit after product costs and fees, "
             "ROAS, break-even ROAS, CAC, and LTV:CAC, then shows how each result shifts as conversion rate, CPC, or budget changes.")
        crumbs = ""
    return f"""<section class="hero">
  <div class="wrap">
    {crumbs}
    <span class="eyebrow">{eyebrow}</span>
    <h1>{E(h1)}</h1>
    <p>{E(p)}</p>
  </div>
</section>
"""


def calculator(industry=None):
    opts = ['<option value="custom">Custom (no baseline)</option>']
    for i in industries:
        chosen = industry["key"] if industry else "ecommerce"
        sel = " selected" if i["key"] == chosen else ""
        opts.append(f'<option value="{i["key"]}"{sel}>{E(i["name"])}</option>')
    v = industry["inputs"] if industry else industries[0]["inputs"]
    aov_label = (industry["valueLabel"] if industry else "Average order / customer value") + " ($)"
    preset_note = (f'{industry["name"]} baseline loaded. These are illustrative starting values; overwrite them with your own ad account metrics.'
                   if industry else f'{industries[0]["name"]} baseline loaded. These are illustrative starting values; overwrite them with your own ad account metrics.')

    def field(fid, label, value, step, hint="", minv="0", extra_label_id=""):
        lid = f' id="{extra_label_id}"' if extra_label_id else ""
        h = f'<span class="hint">{E(hint)}</span>' if hint else ""
        return f"""<div class="field">
        <label for="in_{fid}"><span{lid}>{E(label)}</span>{h}</label>
        <input type="number" id="in_{fid}" name="{fid}" value="{value}" min="{minv}" step="{step}" inputmode="decimal">
      </div>"""

    return f"""<main class="wrap" id="calculator">
  <div class="calc">
    <form class="card" id="calcForm" novalidate aria-labelledby="inputsTitle">
      <h2 id="inputsTitle">Campaign inputs</h2>
      <p class="sub">Everything recalculates as you type.</p>
      <div class="field">
        <label for="in_industry"><span>Industry baseline</span><span class="hint">illustrative</span></label>
        <select id="in_industry" name="industry">
          {"".join(opts)}
        </select>
      </div>
      <p class="preset-note" id="presetNote">{E(preset_note)}</p>
      <fieldset>
        <legend>Traffic and spend</legend>
        {field("spend", "Monthly ad spend ($)", v["spend"], "100", "media only")}
        <div class="two">
          {field("cpc", "Cost per click, CPC ($)", v["cpc"], "0.05", minv="0.01")}
          {field("cvr", "Landing page conversion rate (%)", v["cvr"], "0.1", "click to customer")}
        </div>
      </fieldset>
      <fieldset>
        <legend>Customer value and margin</legend>
        {field("aov", aov_label, v["aov"], "1", extra_label_id="aovLabel")}
        <div class="two">
          {field("margin", "Gross margin (%)", v["margin"], "1", "after COGS")}
          {field("ltv", "Repeat purchase / LTV multiplier", v["ltv"], "0.1", "1 = buys once")}
        </div>
      </fieldset>
      <fieldset>
        <legend>Fees and goals (optional)</legend>
        <div class="two">
          {field("fee", "Fixed agency / creative fee ($ per month)", v["fee"], "50")}
          {field("profit", "Desired net profit margin (% of revenue)", v["profit"], "1")}
        </div>
      </fieldset>
      <div class="toolbar">
        <button type="button" class="btn btn-primary" id="exportCsvBtn">Download CSV</button>
        <button type="button" class="btn btn-ghost" id="shareBtn">Copy shareable link</button>
        <span class="status" id="shareStatus" role="status" aria-live="polite"></span>
        <span class="status" id="csvStatus" role="status" aria-live="polite"></span>
      </div>
    </form>

    <section class="card" aria-labelledby="resultsTitle">
      <h2 id="resultsTitle">Live profit and ROAS forecast</h2>
      <p class="sub">Monthly figures, using lifetime customer value.</p>
      <div class="kpi-grid">
        <div class="kpi"><div class="label">Projected revenue</div><div class="value" id="k_revenue">$0</div><div class="foot">First-order only: <span id="k_firstRevenue">$0</span></div></div>
        <div class="kpi hero-kpi"><div class="label">Net ad profit</div><div class="value pos" id="k_profit">$0</div><div class="foot">After COGS, ad spend and fees</div></div>
        <div class="kpi"><div class="label">Projected ROAS</div><div class="value" id="k_roas">0.00x</div><div class="foot">Revenue / ad spend</div></div>
        <div class="kpi"><div class="label">Break-even ROAS</div><div class="value" id="k_beRoas">0.00x</div><div class="foot">Covers COGS, spend and fees</div></div>
        <div class="kpi"><div class="label">Target ROAS</div><div class="value" id="k_targetRoas">0.00x</div><div class="foot">For your desired profit margin</div></div>
        <div class="kpi"><div class="label">CAC</div><div class="value" id="k_cac">$0</div><div class="foot">Media only: <span id="k_mediaCac">$0</span></div></div>
        <div class="kpi"><div class="label">LTV:CAC ratio</div><div class="value" id="k_ltvcac">0.00x</div><div class="foot">Lifetime value / CAC</div></div>
        <div class="kpi"><div class="label">Monthly clicks</div><div class="value" id="k_clicks">0</div><div class="foot">Ad spend / CPC</div></div>
        <div class="kpi"><div class="label">New customers / month</div><div class="value" id="k_customers">0</div><div class="foot">Clicks x conversion rate</div></div>
        <div class="kpi"><div class="label">Contribution margin / customer</div><div class="value" id="k_contribution">$0</div><div class="foot">LTV x margin minus CAC</div></div>
        <div class="kpi"><div class="label">MER</div><div class="value" id="k_mer">0.00x</div><div class="foot">Revenue / (ad spend + fees)</div></div>
      </div>
      <div class="verdict warn" id="verdict" role="status" aria-live="polite"></div>
    </section>
  </div>
</main>
"""


def sensitivity():
    return """<section class="block" id="sensitivity">
  <div class="wrap">
    <h2>Sensitivity and budget scaling</h2>
    <p class="lead">See how net profit and ROAS respond when your conversion rate or cost per click moves, and what happens when you scale the budget to half, double, or triple its current size.</p>
    <div class="seg" role="group" aria-label="Sensitivity variable">
      <button type="button" data-sens="cvr" class="active" aria-pressed="true">Conversion rate shifts</button>
      <button type="button" data-sens="cpc" aria-pressed="false">CPC shifts</button>
      <button type="button" data-sens="budget" aria-pressed="false">Budget scaling (0.5x to 3x)</button>
    </div>
    <div class="sens-grid">
      <div class="card table-scroll">
        <table id="sensTable">
          <thead><tr><th id="sensHead">Conversion rate</th><th>Customers</th><th>Revenue</th><th>Net profit</th><th>ROAS</th><th>CAC</th></tr></thead>
          <tbody></tbody>
        </table>
        <p class="note">Scenarios hold every other input constant. Real auctions can raise CPC as budgets grow, so treat large scaling tiers as an upper bound.</p>
      </div>
      <div class="card chart-card">
        <svg id="sensChart" role="img" aria-label="Chart of net ad profit bars and ROAS line across scenarios"></svg>
        <div class="legend"><span><i style="background:#14b8a6"></i>Net ad profit (left axis)</span><span><i class="line" style="background:#d97706"></i>ROAS (right axis)</span></div>
      </div>
    </div>
  </div>
</section>
"""


def formulas():
    items = []
    for t, f, d in FORMULAS:
        items.append(f'<article class="formula"><h3>{E(t)}</h3><code>{E(f)}</code><p>{E(d)}</p></article>')
    return f"""<section class="block" id="formulas">
  <div class="wrap">
    <h2>ROAS, CAC, MER and LTV:CAC formulas explained</h2>
    <p class="lead">Every result in the calculator comes from the formulas below. Clicks equal ad spend divided by CPC, and new customers equal clicks multiplied by the conversion rate.</p>
    <div class="formula-grid">
      {"".join(items)}
    </div>
  </div>
</section>
"""


def faq(industry=None):
    items = list(FAQ)
    if industry:
        items = INDUSTRY_CONTENT[industry["key"]]["faq"] + items
    out = []
    for q, a in items:
        out.append(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>")
    return f"""<section class="block" id="faq">
  <div class="wrap">
    <h2>Frequently asked questions</h2>
    <p class="lead">Short answers on ROAS, break-even points, CAC, and how to read the forecast.</p>
    {"".join(out)}
  </div>
</section>
""", items


def industry_links(current=None):
    cards = []
    for i in industries:
        if current and i["key"] == current["key"]:
            continue
        cards.append(f'<a class="ind" href="/benchmarks/{i["slug"]}/"><strong>{E(i["name"])}</strong><span>Open the pre-filled calculator</span></a>')
    return f"""<section class="block" id="industries">
  <div class="wrap">
    <h2>Industry starting baselines</h2>
    <p class="lead">Each industry page opens the calculator pre-filled with illustrative example inputs for that business model. They are starting points, not measured benchmarks, so replace them with your own numbers.</p>
    <div class="ind-grid">
      {"".join(cards)}
    </div>
  </div>
</section>
"""


def industry_sections(industry):
    if not industry:
        return ""
    secs = INDUSTRY_CONTENT[industry["key"]]["sections"]
    out = "".join(f'<article class="formula"><h3>{E(t)}</h3><p>{E(d)}</p></article>' for t, d in secs)
    return f"""<section class="block" id="industry-notes">
  <div class="wrap">
    <h2>Planning paid ads for {E(industry["name"].lower())}</h2>
    <div class="formula-grid" style="margin-top:18px">{out}</div>
  </div>
</section>
"""


def footer():
    links = " · ".join(f'<a href="/benchmarks/{i["slug"]}/">{E(i["short"])}</a>' for i in industries)
    return f"""<footer class="site-footer">
  <div class="wrap cols">
    <div><strong style="color:#fff">AdScale</strong><br>Free ROAS, CAC and ad-spend profit calculator. Results are planning estimates based on the inputs you provide.</div>
    <div>{links}</div>
  </div>
</footer>
<script src="/assets/industries.js" defer></script>
<script src="/assets/calc.js" defer></script>
<script src="/assets/app.js" defer></script>
</body>
</html>
"""


def jsonld(title, desc, path, faq_items, industry=None):
    url = BASE + path
    graph = [{
        "@type": "WebApplication",
        "@id": url + "#app",
        "name": title.split(" | ")[0],
        "url": url,
        "description": desc,
        "applicationCategory": "BusinessApplication",
        "operatingSystem": "Any (web browser)",
        "browserRequirements": "Requires JavaScript",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "featureList": [
            "Projected revenue and net ad profit",
            "Projected, break-even, and target ROAS",
            "CAC and LTV:CAC ratio",
            "Conversion rate, CPC, and budget sensitivity analysis",
            "CSV export and shareable forecast links",
        ],
    }]
    if industry:
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Calculator", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": industry["name"], "item": url},
            ],
        })
    graph.append({
        "@type": "FAQPage",
        "@id": url + "#faq",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items],
    })
    return {"@context": "https://schema.org", "@graph": graph}


def page(industry=None):
    if industry:
        c = INDUSTRY_CONTENT[industry["key"]]
        title, desc = c["title"], c["desc"]
        path = f'/benchmarks/{industry["slug"]}/'
    else:
        title = "ROAS, CAC & Ad-Spend Profit Calculator: Break-Even ROAS and LTV:CAC | AdScale"
        desc = "Free ROAS calculator to project revenue, net ad profit, break-even and target ROAS, CAC, and LTV:CAC from your ad spend, CPC, conversion rate, and margin."
        path = "/"
    faq_html, faq_items = faq(industry)
    body_attr = f' data-industry="{industry["key"]}"' if industry else ""
    return (head(title, desc, path, jsonld(title, desc, path, faq_items, industry))
            + f"<body{body_attr}>\n" + header(industry) + hero(industry) + calculator(industry)
            + sensitivity() + industry_sections(industry) + formulas() + faq_html + industry_links(industry) + footer())


def write(rel, content):
    p = os.path.join(SITE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)


write("index.html", page())
for i in industries:
    write(f'benchmarks/{i["slug"]}/index.html', page(i))

urls = ["/"] + [f'/benchmarks/{i["slug"]}/' for i in industries]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append(f"  <url><loc>{BASE}{u}</loc><changefreq>monthly</changefreq><priority>{'1.0' if u == '/' else '0.8'}</priority></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
write("favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#0f1b2d"/><path d="M12 46l14-16 10 8 16-22" fill="none" stroke="#2dd4bf" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><path d="M40 16h12v12" fill="none" stroke="#f59e0b" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
write("og-image.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="#0f1b2d"/><text x="90" y="250" font-family="Arial, sans-serif" font-size="84" font-weight="700" fill="#ffffff">AdScale</text><text x="90" y="340" font-family="Arial, sans-serif" font-size="48" fill="#5eead4">ROAS, CAC &amp; Ad-Spend Profit Calculator</text><text x="90" y="420" font-family="Arial, sans-serif" font-size="34" fill="#cbd5e1">Break-even ROAS · Target ROAS · LTV:CAC · Sensitivity</text><path d="M760 470l110-120 90 60 150-200" fill="none" stroke="#2dd4bf" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
write("404.html", """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Page not found | AdScale</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/assets/styles.css"></head>
<body><header class="site-header"><div class="wrap"><a class="brand" href="/">AdScale</a></div></header>
<main class="wrap" style="padding:60px 20px"><h1>Page not found</h1><p>That page does not exist. <a href="/">Open the ROAS calculator</a>.</p></main></body></html>
""")
print("built", len(urls), "indexable pages")
