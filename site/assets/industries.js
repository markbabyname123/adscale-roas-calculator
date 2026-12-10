/* Illustrative starting baselines for each sector. These are rounded example inputs,
   not measured statistics. Every field can be overwritten with your own ad account numbers. */
(function (root) {
  var INDUSTRIES = [
    {
      key: "ecommerce", slug: "ecommerce", name: "E-Commerce & DTC", short: "E-Commerce",
      valueLabel: "Average order value", unit: "order",
      inputs: { spend: 6000, cpc: 0.95, cvr: 2.6, aov: 72, margin: 55, ltv: 1.5, fee: 500, profit: 10 },
      blurb: "Online stores usually pay modest amounts per click, and the real question is whether repeat orders lift lifetime value enough to cover acquisition cost. The repeat purchase multiplier lets you model first-order economics and lifetime economics side by side."
    },
    {
      key: "realestate", slug: "real-estate", name: "Real Estate & Mortgage", short: "Real Estate",
      valueLabel: "Average commission or fee per closed client", unit: "closed client",
      inputs: { spend: 4000, cpc: 2.60, cvr: 0.5, aov: 6500, margin: 45, ltv: 1.1, fee: 1000, profit: 15 },
      blurb: "Real estate and mortgage campaigns convert clicks into leads, and only a fraction of leads close. Enter your conversion rate from click to closed client, and use the commission or origination fee as the customer value."
    },
    {
      key: "legal", slug: "legal", name: "Legal Services", short: "Legal",
      valueLabel: "Average fee per signed client", unit: "signed client",
      inputs: { spend: 10000, cpc: 9.50, cvr: 1.6, aov: 4200, margin: 65, ltv: 1.0, fee: 2000, profit: 20 },
      blurb: "Legal keywords are among the most expensive clicks online, so small changes in conversion rate swing profit sharply. Model the signed-client rate, not the lead rate, unless your customer value is per lead."
    },
    {
      key: "saas", slug: "saas", name: "B2B SaaS & Tech", short: "B2B SaaS",
      valueLabel: "Average first-year contract value", unit: "customer",
      inputs: { spend: 12000, cpc: 4.20, cvr: 1.1, aov: 1800, margin: 80, ltv: 2.5, fee: 1500, profit: 15 },
      blurb: "SaaS acquisition pays back over months of subscription revenue. Use first-year contract value as the order value and the LTV multiplier for expected renewals, then check whether the LTV:CAC ratio supports scaling."
    },
    {
      key: "finance", slug: "finance", name: "Finance & Insurance", short: "Finance",
      valueLabel: "Average revenue per new policy or account", unit: "new customer",
      inputs: { spend: 8000, cpc: 3.90, cvr: 3.2, aov: 850, margin: 60, ltv: 2.0, fee: 800, profit: 15 },
      blurb: "Insurance and financial products often earn most of their margin on renewals. Set the repeat purchase multiplier to the average number of policy terms a customer stays, and keep the gross margin honest about claims and servicing costs."
    },
    {
      key: "local", slug: "local-services", name: "Local Home Services", short: "Local Services",
      valueLabel: "Average job value", unit: "booked job",
      inputs: { spend: 3000, cpc: 5.50, cvr: 6.0, aov: 380, margin: 50, ltv: 1.3, fee: 400, profit: 15 },
      blurb: "Plumbers, HVAC, roofing, and cleaning companies often see high conversion rates from calls and quote forms, but job values vary widely. Enter the average ticket for a booked job and include seasonal repeat work in the multiplier."
    },
    {
      key: "healthcare", slug: "healthcare", name: "Healthcare & Dental", short: "Healthcare",
      valueLabel: "Average revenue per new patient", unit: "new patient",
      inputs: { spend: 3500, cpc: 3.60, cvr: 5.0, aov: 320, margin: 55, ltv: 3.0, fee: 600, profit: 15 },
      blurb: "Dental and medical practices acquire patients who often return for years of visits. A higher LTV multiplier reflects recall visits and treatment plans, which can make a first-visit loss acceptable."
    },
    {
      key: "education", slug: "education", name: "Education & Courses", short: "Education",
      valueLabel: "Average tuition or course price", unit: "enrollment",
      inputs: { spend: 5000, cpc: 2.10, cvr: 3.4, aov: 450, margin: 75, ltv: 1.2, fee: 500, profit: 15 },
      blurb: "Course creators and schools have high gross margins but long consideration cycles. Use the enrollment conversion rate from ad click, and add upsells or follow-on courses through the LTV multiplier."
    }
  ];
  root.ADSCALE_INDUSTRIES = INDUSTRIES;
  if (typeof module !== "undefined" && module.exports) module.exports = INDUSTRIES;
})(typeof window !== "undefined" ? window : globalThis);
