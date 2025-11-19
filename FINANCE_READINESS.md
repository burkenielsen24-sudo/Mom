# Finance Readiness & Growth Playbook

Purpose: practical, actionable steps to position the business for loans, benefit from
the time value of money, and accelerate global reach. This file collects the most
relevant policies, checklists, and quick actions developers and founders can run
from this repo.

1) Big picture goals
- Be loan-ready: clean financials, clear cashflow forecasts, strong credit profile,
  and a concise loan package for banks or alternative lenders.
- Use the time value of money (TVM) to make capital decisions: compare borrowing
  vs. investing, compute NPV/IRR on projects, and prefer earlier positive cashflows.
- Expand globally: start with payment rails, local compliance, localized marketing,
  and performance metrics to prioritize markets.

2) Immediate checklist to prepare for loans (priority order)
- Organize financial records
  - 12–24 months of bank statements, tax returns, P&L and balance sheet (monthly if possible).
  - Use clean bookkeeping (QuickBooks/Xero or clear CSV exports). Put sanitized copies in `data/` only for demos.
- Create a 3-year financial forecast
  - Monthly cashflow projection for year 1, quarterly for years 2–3.
  - Include revenue assumptions, gross margin, operating expenses, hiring, and capex.
- Prepare a loan package
  - Executive summary (use case for loan, amount, term, use of funds).
  - 3–5 year cashflow and debt-service schedule.
  - Collateral documentation and ownership structure.
  - Personal/business credit score history and two trade references.
- Key ratios lenders care about
  - Debt Service Coverage Ratio (DSCR) = EBITDA / Debt Service (aim >1.25)
  - Current ratio = Current Assets / Current Liabilities
  - Gross margin and operating margin trends
  - Leverage metrics (Debt/EBITDA)
- Improve credit profile and lender fit
  - Build a business credit file (Dun & Bradstreet) and keep personal credit healthy.
  - Choose lender type to fit stage: local bank or SBA for lower rates; alternative lenders for speed.

3) Financing options (pros/cons)
- Bank term loans / SBA loans: lower rates, longer terms, thorough documentation.
- Business lines of credit: flexible working capital; good for seasonality.
- Equipment financing / leasing: preserves cash, matches life of asset.
- Merchant cash advances / revenue-based: quick but expensive; use sparingly.
- Venture debt / convertible debt: for growth companies with venture backing.

4) Time Value of Money (practical guidance)
- Use NPV and IRR to evaluate projects. Prefer projects with positive NPV at your target discount rate.
- Use discount rate = cost of capital (loan interest after tax + equity premium). For quick tests, start with 8–15% depending on risk.
- Consider early repayment benefits vs. liquidity needs; refinancing may lower average cost.

5) Global expansion checklist (practical steps)
- Validate demand: run low-cost ads, collect email signups, run small pilots in target markets.
- Payments and FX: integrate with payment providers that support local cards and currencies (Stripe, Adyen, PayPal) and consider multi-currency bank accounts.
- Legal & tax: register local entity only when market justified; consider VAT/GST obligations and local consumer protection laws.
- Localization: translate key pages, localize pricing, and adapt marketing creatives.
- Customer support & returns: plan for time zone coverage and clear return/refund policy.

6) Operational & bookkeeping tasks to prioritize
- Establish monthly close routine (update P&L, reconcile bank accounts).
- Track AR/AP aging and set collection policies.
- Maintain a cash buffer (3-6 months runway) before applying for major loans.

7) Quick technical actions we added in this repo (how to use)
- `tools/financial_model.py` — compute NPV/IRR from a CSV of cashflows; run locally to evaluate projects.
  - Example: `python tools/financial_model.py data/financials_fixture.csv --rate 0.10`
- `FINANCE_READINESS.md` — this file; use it as a checklist and update numbers to match your specific business.

8) Next recommended deliverables (I can implement these)
- A complete 3-year financial model template (spreadsheet or CSV generator).
- A loan package template (one-pager + financial appendix) suitable for banks.
- Market prioritization matrix for global rollout with quick experiment playbook.

If you want, I can scaffold the 3-year model and a loan package template next. Tell me which deliverable to prioritize.
