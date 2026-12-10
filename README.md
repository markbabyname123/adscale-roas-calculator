# AdScale: ROAS, CAC & Ad-Spend Profit Calculator

Live: https://adscale-roas-calculator.pages.dev/

Free, client-side calculator for projected revenue, net ad profit, projected/break-even/target ROAS, CAC, LTV:CAC, MER, sensitivity and budget scaling, CSV export and shareable links. Eight industry pages under `/benchmarks/` use illustrative starting baselines.

- `site/` is the deployed static site. `python build.py` regenerates HTML pages, sitemap and robots from `site/assets/industries.js`.
- `test_site.py` runs headless Playwright checks (`python test_site.py https://adscale-roas-calculator.pages.dev`).
- Deploy: `markbabyname123/civic-sites` > `.github/workflows/adscale-deploy.yml` deploys `site/` from this repo's main branch to the Cloudflare Pages project `adscale-roas-calculator` (on demand and every hour at :25). This repo's `check.yml` builds and checks each push.
