# Video 1 — how I built the system with AI

**Human-paced recording script.** Target: about 5:00–5:20. Hard cap: 6:00. Bracketed text is a filming direction, not spoken text. Keep your face visible.

## Opening — 0:00 to 0:30

[Show your face, then the Capstone title screen.]

I built this Capstone by combining two earlier finance projects with AI-assisted development.

I used OpenAI GPT-6 through Codex to help read the project requirements, reuse and connect the earlier code, test the calculations, and draft the documentation. I used Purdue GenAI Studio separately to review the evidence behind the assumptions.

The analysis is mine, and the final decision is mine. This is an educational research system, not investment advice.

## The problem and starting point — 0:30 to 1:20

[Show Committee overview.]

The problem I wanted to solve was simple: a company valuation should not automatically become a portfolio position.

The company might have downside risk. The data might come from different dates. Or the portfolio might not have enough evidence to support the target return.

Project 1 gave me the ELV company workbench. It includes linked statements, operating assumptions, an equity cash-flow valuation, scenarios, sensitivities, peer references, and a reverse DCF.

Project 2 gave me the portfolio engine. It includes benchmark comparisons, return and volatility estimates, a Treasury-based target, and constrained allocation logic.

I kept those capabilities, but I made the boundary clear. ELV keeps the insurer-specific FCFE and cost-of-equity model. Other saved tickers use a more general research screen. I did not claim that the ELV model proves statutory capital or cash distributable from regulated subsidiaries.

## What I changed — 1:20 to 2:20

[Show Corporate analysis, Portfolio construction, and Integration & risk.]

The major change was connecting the company analysis to the portfolio decision.

The ELV low case is about 267 dollars per share. Compared with the historical reference price, that implies a modeled downside of about 24 percent.

The policy allows only a one-percent scenario loss for an ELV position. That produces a diagnostic position limit of about 4.2 percent. Since the requested position is 5 percent, the app holds the recommendation and authorizes zero new capital.

The portfolio side also became more cautious. I added a one-percentage-point durability buffer and an earlier-period holdout check. The default ETF mix is 35 percent BIL and 65 percent VTI. Its historical net estimate is 8.61 percent, but it does not clear the buffer-aware target. So I describe it as a historical diagnostic, not a seven-year forecast.

I also added the custom portfolio workflow and a Monte Carlo tab. Monte Carlo uses the saved lowest-risk 10-point-grid result and resamples complete historical monthly return rows. It shows a distribution of scenarios; it does not claim to predict the future.

## The AI component — 2:20 to 4:05

[Show `ai_review.py` and the saved Purdue artifact. Do not show an API key.]

The load-bearing AI component is the evidence review. The Python model does the calculations. Purdue GenAI reviews the assumptions and retained evidence for conflicts, missing conditions, and limitations.

I made one account-backed request using the Purdue model `gemma4:26b-a4b`. The prompt required a structured finding for every evidence source, an exact quotation, an assessment, and a rationale. It also told the model not to invent facts or issue trading instructions.

The response raised useful concerns. For example, it questioned whether a consolidated cash floor proves statutory capital or cash distributable from the insurer’s regulated subsidiaries. It also questioned the classification of investment income, the assumption about recurring losses, the normalized tax rate, the depreciation and amortization scope, and the limited evidence for portfolio performance and implementation costs.

The first response came back inside a Markdown code fence, so the original guard rejected it. I preserved the response and revalidated it locally under the newer guard. That fixed the formatting issue, but the decision gate stayed on hold because the findings still contained challenges and uncertainty.

The app now also checks that a quote is copied exactly from the retained source text. If the model paraphrases or changes punctuation, the app rejects the quote instead of treating it as evidence.

## Ownership and conclusion — 4:05 to 5:15

[Show the human review note and decision memo.]

My personal conclusion was qualified, not automatic approval. The arithmetic around investment income is visible, but its economic meaning is not fully proven. I need better evidence about cash conversion and parent distribution before reconsidering the company valuation.

I also ran the locked portfolio experiment with AI closed. I committed the prediction before testing the changed target. When the target increased from 13 percent to 16 percent, the feasible allocation disappeared under the fixed volatility limit. The exact predicted weights did not appear, and I preserved that result instead of changing the story afterward.

I own the analysis and the decision. The remaining limitations are date alignment, insurer capital, combined portfolio risk, liquidity, taxes, implementation costs, and the fact that historical estimates are not guarantees.

The system is useful for controlled paper research. Its current decision is to defer approval and authorize no new capital.
