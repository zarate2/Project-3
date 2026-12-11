# Video 3 — committee presentation

**Human-paced recording script.** Target: about 6:30–7:15. Hard cap: 8:00. Bracketed text is a filming direction, not spoken text. Keep your face visible and keep the live application open.

## Opening and recommendation — 0:00 to 0:55

[Open on the live application with your face visible.]

My recommendation has two parts.

First, hold the integrated investment recommendation. Authorize zero percent new capital and keep ELV as a paper scenario.

Second, defer approval of this system for decision use. The application is useful for reproducible research, but the current evidence is not strong enough for a current capital-allocation decision.

Those are different decisions. We can continue paper research while keeping real capital unauthorized.

I used OpenAI GPT-6 through Codex to help build and test the system, and Purdue GenAI Studio to review retained evidence. The analysis is mine, and the final decision is mine. This is for education, not investment advice.

The method boundary is also important. ELV is a regulated insurer, so the app keeps an FCFE and cost-of-equity model. That model does not prove statutory capital or cash distributable from regulated subsidiaries. FCFF/WACC belongs to the older Project 1 requirement, not this Capstone requirement.

## Live base output — 0:55 to 2:15

[Show Corporate analysis.]

The ELV valuation is retrospective. The valuation date is December 31, 2025, and the filing was published afterward.

The selected value is about 365 dollars per share. The low case is about 267 dollars. Compared with the historical reference price, that low case implies roughly 24 percent modeled downside.

That is a scenario, not a probability forecast or current price target.

[Show Portfolio construction.]

The separate ETF information set produces a constrained mix of 35 percent BIL and 65 percent VTI. Its historical net estimate is 8.61 percent with 10.28 percent volatility against an 8.34 percent target.

I added a one-point durability buffer, and the result does not clear that buffer. The earlier 60-month holdout passes the raw rules, but neither result proves future performance.

[Show Monte Carlo.]

The custom workflow can pass its lowest-risk ten-point-grid portfolio into a historical-bootstrap Monte Carlo. That tab shows conditional scenario ranges. It is not a forecast.

## Why the company changes the portfolio decision — 2:15 to 3:25

[Show Integration and risk.]

The corporate analysis is load-bearing because it changes the possible position size.

The policy allows a one-percent scenario loss from an ELV position. Dividing that budget by the roughly 24 percent modeled downside gives a diagnostic maximum weight of about 4.2 percent.

A five-percent request would exceed the displayed loss budget. The app can show a proportional funding illustration, but it does not claim that the combined ELV and ETF mix has a validated return or volatility.

So the system displays a defer verdict and authorizes zero capital.

## Failure behavior and trust — 3:25 to 4:20

[Show Reports and validation and the failure demonstration.]

The system also tests failure, not just success.

If the corporate cash bridge is inconsistent, the downstream position calculation is withheld. If the valuation and reference dates are incompatible, the bridge stops too. When the inputs are repaired, the calculation recovers.

That is important because a polished number is not enough. A bad shared input should stop the investment conclusion.

The development suite passed 17 tests, including the finance logic, integration sizing, custom portfolios, Monte Carlo, AI guards, buffer and holdout checks, all nine pages, and an isolated copy run.

## AI evidence and my review — 4:20 to 5:35

[Show AI evidence review and the saved artifact.]

The AI component reviews the evidence behind the assumptions. It does not perform the deterministic valuation or issue a trading instruction.

The Purdue review questioned whether consolidated cash proves statutory or distributable capital. It also questioned the treatment of investment income, recurring losses, tax normalization, depreciation and amortization, legal items, and the limited evidence for portfolio performance, liquidity, taxes, and implementation costs.

The first response failed the presentation guard because it was inside a Markdown fence. I preserved it and revalidated it locally. The format issue was fixed, but the recommendation remained on hold because the findings still contained challenges and uncertainty.

My own review qualified the investment-income assumption. The arithmetic is visible, but the economic interpretation is not fully proven. I need better cash-conversion and parent-distribution evidence before reconsidering the valuation.

## Monitoring and committee ask — 5:35 to 6:50

[Show the decision memo, then return to the live app.]

I would revisit the recommendation only after the sources are current and consistently dated, the company valuation is reviewed, cash conversion and parent-distribution capacity are supported, and combined risk, cost, and liquidity evidence are available.

The position limit must also be recomputed whenever the downside or loss budget changes.

The locked experiment supports this caution. With AI closed, increasing the target from 13 percent to 16 percent while keeping the volatility limit fixed removed every feasible ten-point-grid alternative. The predicted weights did not appear, and I preserved that result.

My committee ask is: allow continued paper research, authorize no new capital, and defer system approval for decision use.

The application is ready to demonstrate the workflow and its failure boundaries. Approval should wait for the missing evidence. Thank you.
