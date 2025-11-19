# Investment Playbook — High Velocity Global Deployment

Purpose: provide a concise, repeatable playbook for sourcing, diligencing, executing
and operating small-to-medium investments in the Global South. Use this as the
canonical checklist and a living document that teams and AI agents can follow.

1) One-line thesis
- Invest in scalable local businesses with repeatable unit economics and measurable
  impact (jobs, income, services) using standardized, fast diligence and repeatable
  operating playbooks.

2) Sourcing (fast funnel)
- Channels: local accelerators, PBS/local media, referral from existing portfolio,
  and targeted paid campaigns for founders.
- Intake form: capture name, company, country, sector, ask (ticket), stage, revenue, contact.
- Screening rules (auto): minimum revenue or clear growth signals, ticket size fits vehicle, and basic founder fit.

3) Initial diligence (48–72 hours light review)
- Founders & team: LinkedIn + 1 reference.
- Unit economics: ARPU, CAC, gross margin, payback period.
- Cash runway & burn: months runway pre/post investment.
- Market & competitors: TAM, defensibility, growth channels.
- Legal flags: ownership structure, outstanding litigation, IP clarity.

4) Full diligence checklist (if passes initial)
- Financials: last 12 months P&L, bank statements, cap table history.
- Customer validation: 3–5 reference customers, demo of product usage metrics.
- Legal & compliance: local counsel review for registration, licensing, tax exposure.
- Impact KPIs: baseline metrics for jobs, revenue growth, inclusion (women/SME), environmental risk.

5) Term sheet essentials (short-form)
- Amount, type (equity/debt/revenue-based), valuation or multiple, expected close date.
- Board/observation rights, reporting cadence (monthly cashflow + quarterly KPIs).
- Use of funds and milestones for tranche releases.

6) Post-investment operating playbook
- 30/60/90 day onboarding: assign lead partner, set KPIs, provide playbook for sales/ops.
- Monthly reporting: P&L, cashflow, KPIs, runway.
- Support pillars: hiring, marketing, distribution partnerships, supply chain.

7) Risk controls & blended finance
- Consider first-loss grant or local guarantee to derisk new markets.
- Use escrow/tranches tied to milestones for disbursement.

8) Impact measurement
- Track a small set of standardized KPIs (jobs created, revenue growth, customers reached).
- Collect baseline and quarterly updates; use anonymized, aggregate reporting for LPs.

9) Data model & pipeline fields
- Use `data/deal_pipeline.csv` with canonical columns: `id,name,stage,ticket_size,local_partner,country,expected_close,risk_score,tags,notes`.

10) Community‑First Pledge
- We prioritize opportunities that demonstrably benefit families, improve everyday life for pets, and support active lifestyles.
  - Selection factors: family impact (products/services that make family life easier), pet-inclusive market fit (pet-care, pet-services), local job creation, and accessibility for everyday users.
  - Canonical tags for pipeline and filtering: `family-first`, `pet-care`, `active-lifestyle`, `community-led`, `local-jobs`.

11) Next steps (repo actions I can create)
- Add a CSV-backed pipeline UI (`app/pipeline.py`) to list, add, edit deals and export pipeline.
- Generate a one-page term-sheet template and loan package appendix (CSV/Excel output).
- Build standard email sequences for sourcing and LP updates.

Use this playbook to standardize execution. Tell me which next artifact you want populated first (pipeline UI, term-sheet template, or 3-year model).
