# Capstone — executed development output

OpenAI GPT-6 through Codex assisted implementation, checks and drafting. Runtime AI gate: PENDING. This offline command intentionally makes no AI call and does not load the retained Purdue artifact. I own the analysis and decision. For education, not investment advice.

Generated UTC: 2026-12-10T20:47:32.485885+00:00; version 0.1.0

**Action:** HOLD integrated recommendation pending AI evidence review; sizing below is a diagnostic only.

**System verdict:** DEFER for decision use. Capital authorized: 0%.

## Corporate analysis

ELV retrospective valuation date: 2025-12-31; filing publication: 2026-02-06. Later filing evidence means this is not a contemporaneous backtest.

Valuation: $365.24/share; terminal share 74.91%.

Corporate settings:
```json
{
  "growth": 3.0,
  "margin_shift": 0.0,
  "expense_shift": 0.0,
  "claims_days": 42.06944941068525,
  "capex": 1116.0,
  "tax": 24.0,
  "investment_income": 1796.0,
  "debt_rate": 4.374960993571741,
  "repayment": 1000.0,
  "buyback": 2605.0,
  "ke": 10.0,
  "terminal_growth": 2.5
}
```

## Portfolio analysis

ETF decision date: 2026-11-23; Treasury 4.34%; target 8.34%; 60 monthly returns through 2026-10.

| Portfolio | Weights BIL / IEF / LQD / VTI | Gross | Net proxy | Volatility | Modeled verdict | Deployment |
| --- | --- | --- | --- | --- | --- | --- |
| Equal weight | 25.00% / 25.00% / 25.00% / 25.00% | 3.46% | 3.21% | 7.54% | FAIL: Net return proxy >= Treasury rate + premium | FAIL — validation and review incomplete |
| Inverse volatility | 87.49% / 5.47% / 4.33% / 2.71% | 3.45% | 3.20% | 1.34% | FAIL: Net return proxy >= Treasury rate + premium | FAIL — validation and review incomplete |
| 60/40 benchmark | 0.00% / 20.00% / 20.00% / 60.00% | 6.69% | 6.44% | 11.98% | FAIL: Net return proxy >= Treasury rate + premium | FAIL — validation and review incomplete |
| Constrained portfolio | 35.00% / 0.00% / 0.00% / 65.00% | 8.86% | 8.61% | 10.28% | PASS | FAIL — validation and review incomplete |

Return durability diagnostics: raw target 8.34%; sized buffer target 9.34%; buffer status FAIL — historical cushion below policy buffer; earlier holdout status PASS.

Holdout details:
```json
{
  "status": "PASS",
  "selection_window_months": 60,
  "holdout_window_months": 60,
  "selected_weights": [
    0.35,
    0.0,
    0.0,
    0.65
  ],
  "net_return": 0.12240597638027491,
  "volatility": 0.10243891454717136,
  "first_return_month": "2016-11-01",
  "last_return_month": "2021-10-01",
  "meets_target": true,
  "meets_volatility_limit": true,
  "reason": "The current lowest-risk grid weights were evaluated on the earlier retained monthly-return window."
}
```

Portfolio settings:
```json
{
  "version": "0.2.1",
  "portfolio_label": "U.S. stock and bond portfolio",
  "decision_date": "2026-11-23",
  "horizon_years": 7,
  "scheduled_withdrawals": false,
  "tickers": [
    "BIL",
    "IEF",
    "LQD",
    "VTI"
  ],
  "benchmark_weights": [
    0,
    0.2,
    0.2,
    0.6
  ],
  "return_premium": 0.04,
  "additional_annual_cost": 0.0025,
  "return_buffer": 0.01,
  "volatility_limit": 0.12,
  "equity_weight_limit": 1.0,
  "window_months": 60,
  "equity_return_shift": 0.0
}
```

## Corporate-to-investment bridge

The low/selected corporate valuation sets an ELV scenario loss; loss budget divided by loss sets a position limit. The illustrative ELV weight is funded by scaling the ETF core. This is not an optimized combined portfolio.

```json
{
  "policy": {
    "requested_weight": 0.05,
    "position_cap": 0.1,
    "loss_budget": 0.01,
    "reference_price": 350.55,
    "reference_date": "2025-12-31",
    "valuation_date": "2025-12-31"
  },
  "valid": true,
  "errors": [],
  "stress_value_per_share": 267.4763089002433,
  "scenario_loss_fraction": 0.23698100442092918,
  "max_elv_weight": 0.04219747495979826,
  "requested_scenario_loss": 0.011849050221046459,
  "candidate_scenario_loss": 0.01,
  "illustrative_weights": {
    "BIL": 0.33523088376407056,
    "IEF": 0.0,
    "LQD": 0.0,
    "VTI": 0.6225716412761311,
    "ELV": 0.04219747495979826
  },
  "funding": "Scale all ETF core weights proportionately to fund ELV.",
  "combined_return": null,
  "combined_volatility": null,
  "capital_authorized": 0,
  "action": "HOLD integrated recommendation pending AI evidence review; sizing below is a diagnostic only.",
  "system_verdict": "DEFER",
  "ai_gate": "PENDING",
  "review_reasons": [
    "Required AI evidence review is pending or on hold.",
    "Corporate valuation and ETF estimation dates differ; this is a historical illustration.",
    "Combined ELV/ETF returns, covariance, costs, and liquidity have not been validated.",
    "Insurer distributable capital and the final mandate require human review.",
    "The selected ETF core does not clear its sized return-durability buffer; the raw historical estimate is not a forward forecast."
  ],
  "scope": "Hypothetical exposure budget; scenario loss is not a maximum loss or a probability.",
  "reversal_triggers": [
    "Refresh/align source dates before a current decision.",
    "Validate extended-portfolio risk, costs and liquidity.",
    "Resolve AI challenges and document personal review.",
    "Recompute or stop on corporate-check, source-integrity or mandate failure."
  ]
}
```

## Limits and reversal conditions

- Required AI evidence review is pending or on hold.
- Corporate valuation and ETF estimation dates differ; this is a historical illustration.
- Combined ELV/ETF returns, covariance, costs, and liquidity have not been validated.
- Insurer distributable capital and the final mandate require human review.
- The selected ETF core does not clear its sized return-durability buffer; the raw historical estimate is not a forward forecast.
- Refresh/align source dates before a current decision.
- Validate extended-portfolio risk, costs and liquidity.
- Resolve AI challenges and document personal review.
- Recompute or stop on corporate-check, source-integrity or mandate failure.

Full inputs, linked statements, source metadata, checks and results: results.json. No combined return or volatility is claimed. This run is AI-assisted development evidence, not my locked experiment.
