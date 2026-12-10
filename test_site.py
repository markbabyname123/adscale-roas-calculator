import csv, io, json, sys
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8781"
pages = ["/", "/benchmarks/ecommerce/", "/benchmarks/real-estate/", "/benchmarks/legal/", "/benchmarks/saas/", "/benchmarks/finance/", "/benchmarks/local-services/", "/benchmarks/healthcare/", "/benchmarks/education/", "/sitemap.xml", "/robots.txt"]
errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(accept_downloads=True, permissions=["clipboard-read", "clipboard-write"])
    for path in pages:
        pg = ctx.new_page()
        pg.on("console", lambda m, path=path: errs.append((path, "console." + m.type, m.text)) if m.type in ("error",) else None)
        pg.on("pageerror", lambda e, path=path: errs.append((path, "pageerror", str(e))))
        r = pg.goto(BASE + path)
        pg.wait_for_timeout(400)
        info = ""
        if path.endswith("/") and not path.endswith(".xml"):
            k = {i: pg.inner_text("#" + i) for i in ["k_revenue", "k_profit", "k_roas", "k_beRoas", "k_targetRoas", "k_cac", "k_ltvcac", "k_clicks", "k_customers", "k_contribution", "k_mer"]}
            lds = pg.eval_on_selector_all('script[type="application/ld+json"]', "els => els.map(e => e.textContent)")
            types = []
            for l in lds:
                d = json.loads(l)
                types += [g["@type"] for g in d["@graph"]]
            rows = pg.eval_on_selector_all("#sensTable tbody tr", "els => els.length")
            bars = pg.eval_on_selector_all("#sensChart rect.bar", "els => els.length")
            info = f"kpis={k} ld={types} sensRows={rows} bars={bars} ind={pg.get_attribute('body','data-industry')}"
        print(r.status, path, info)
        pg.close()
    # interaction test
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(("interact", "pageerror", str(e))))
    pg.goto(BASE + "/")
    pg.wait_for_timeout(300)
    pg.fill("#in_spend", "5000"); pg.fill("#in_cpc", "2"); pg.fill("#in_cvr", "4"); pg.fill("#in_aov", "200")
    pg.fill("#in_margin", "50"); pg.fill("#in_ltv", "1"); pg.fill("#in_fee", "0"); pg.fill("#in_profit", "10")
    pg.wait_for_timeout(200)
    k = {i: pg.inner_text("#" + i) for i in ["k_revenue", "k_profit", "k_roas", "k_beRoas", "k_targetRoas", "k_cac", "k_ltvcac", "k_clicks", "k_customers", "k_contribution"]}
    # expected: clicks 2500, cust 100, rev 20000, profit 20000*.5-5000=5000, roas 4, be 2, target 5000/(5000*.4)=2.5, cac 50, ltv:cac 4, contrib 100-50=50
    print("INTERACT", k)
    print("VERDICT", pg.inner_text("#verdict"))
    for mode in ["cpc", "budget"]:
        pg.click(f'[data-sens="{mode}"]')
        pg.wait_for_timeout(150)
        print(mode, pg.eval_on_selector_all("#sensTable tbody tr", "els => els.map(e => e.innerText)"))
    pg.click('[data-sens="budget"]')
    pg.screenshot(path="/workspace/adscale-roas-calculator/shot-budget.png", full_page=False)
    # csv
    with pg.expect_download() as dl:
        pg.click("#exportCsvBtn")
    d = dl.value
    content = open(d.path(), encoding="utf-8-sig").read()
    rows = list(csv.reader(io.StringIO(content)))
    print("CSV rows", len(rows), "sample:", rows[:6])
    print("CSV parsed ok" if all(len(r) in (0,1,2,7) for r in rows) else "CSV odd column counts")
    # share
    pg.click("#shareBtn")
    pg.wait_for_timeout(300)
    clip = pg.evaluate("navigator.clipboard.readText()")
    print("SHARE", clip, "| status:", pg.inner_text("#shareStatus"))
    pg2 = ctx.new_page()
    pg2.goto(clip)
    pg2.wait_for_timeout(300)
    print("RESTORED spend", pg2.input_value("#in_spend"), "cpc", pg2.input_value("#in_cpc"), "cvr", pg2.input_value("#in_cvr"), "profit", pg2.inner_text("#k_profit"))
    # mobile
    m = b.new_context(viewport={"width": 390, "height": 844}).new_page()
    m.goto(BASE + "/benchmarks/legal/")
    m.wait_for_timeout(300)
    ow = m.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    print("mobile horizontal overflow px:", ow)
    m.screenshot(path="/workspace/adscale-roas-calculator/shot-mobile.png")
    pg.screenshot(path="/workspace/adscale-roas-calculator/shot-desktop.png")
    b.close()
print("ERRORS:", errs if errs else "none")
