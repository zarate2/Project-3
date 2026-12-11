# Video 2 — technical overview

**Human-paced recording script.** Target: about 8:30–9:15. Hard cap: 10:00. Bracketed text is a filming direction, not spoken text. Keep your face visible. Do not read every file name or table row; show the screen and explain the purpose.

## Opening and boundary — 0:00 to 0:35

[Show your face, then the running application.]

This is the technical overview of my Capstone research system.

I used OpenAI GPT-6 through Codex to help connect the earlier projects, test the system, and draft the documentation. I used Purdue GenAI Studio for a separate evidence review. The analysis is mine, and the final decision is mine.

The system does not automatically turn a valuation into a trade. It is designed to show assumptions, constraints, failure behavior, and reasons to defer.

One important method boundary is that ELV is a regulated insurer. The reused company model uses FCFE and cost of equity. It does not prove statutory capital or cash distributable from regulated subsidiaries. FCFF/WACC belongs to the older Project 1 requirement, not this Capstone requirement, so that method boundary is disclosed rather than hidden.

## Startup and structure — 0:35 to 1:25

[Show the README and Capstone folder.]

A new user can create a virtual environment, install the requirements, and launch Streamlit from the Capstone folder. The retained-data workflow does not need an API key.

There is also an offline command, `python3 run.py`, which creates the visible report and results file. The test suite uses standard Python unittest discovery.

The main application is `app.py`. The corporate and investment engines stay in their own folders. `integration.py` connects them. The research, watchlist, custom portfolio, and Monte Carlo modules support the newer workflow. `ai_review.py` contains the explicit AI call and the output guard.

The app has nine workspaces: company research, portfolio construction, watchlist and custom portfolios, Monte Carlo, integration, AI evidence review, and reporting.

## Corporate model — 1:25 to 2:35

[Open Corporate analysis. Show the dates, controls, and scenario tabs.]

The ELV model is a retrospective company-specific workbench. Its valuation date is December 31, 2025, and the filing was published later.

The page shows the linked statements, operating controls, low, base, and high scenarios, sensitivity analysis, a reverse DCF, peer references, and checks.

The selected value is about 365 dollars per share. The low case is about 267 dollars. Those numbers are scenario outputs, not a current target price.

The model also shows its limitations. Consolidated FCFE is only a proxy. The cash floor does not establish regulated-subsidiary capital or parent-distributable cash. Investment income, taxes, future losses, and depreciation and amortization still require judgment and supporting evidence.

## Portfolio and custom workflow — 2:35 to 4:10

[Open Portfolio construction, then Watchlist and portfolio.]

The original ETF page preserves the benchmark, equal weighting, inverse-volatility weighting, a constrained search, the Treasury signal, and stress cases.

The retained constrained result is 35 percent BIL and 65 percent VTI. Its historical net estimate is 8.61 percent with 10.28 percent volatility against an 8.34 percent raw target.

I added a one-point durability buffer. The buffer-aware target is 9.34 percent, so the historical result does not clear that extra margin. I also evaluate the same weights on an earlier 60-month holdout. That holdout passes the raw rules, but it is still not proof of future performance.

The watchlist workflow lets a user save a ticker, fetch or upload adjusted-price history, choose weights, and compare the user portfolio with equal weighting, inverse volatility, and a ten-point grid. Missing data, invalid weights, gaps, and source failures stop the calculation instead of creating a silent result.

[Open Monte Carlo after the portfolio test.]

Monte Carlo uses the saved lowest-risk ten-point-grid result. It samples complete historical monthly rows with replacement, applies the fixed weights, and reports terminal-value and annualized-return percentiles.

It is a historical scenario diagnostic. It is not a forecast, a maximum-loss estimate, or part of the deterministic report.

## Corporate-to-investment bridge — 4:10 to 5:30

[Open Integration and risk.]

The bridge is the material integration in the project.

It takes the ELV downside, requested position, concentration cap, and loss budget. With a one-percent loss budget and approximately 24 percent modeled downside, the diagnostic ELV position limit is about 4.2 percent.

A requested five-percent position would exceed that scenario budget. The app can show a proportional funding illustration, but it intentionally leaves combined portfolio return and volatility blank. The corporate and ETF dates differ, and the combined risk has not been validated.

The result is therefore a paper scenario. Capital authorized is zero, and the system verdict is defer.

The bridge also carries failure behavior. A bad corporate cash check or incompatible date withholds downstream sizing. Restoring valid inputs restores the calculation. That makes the corporate model load-bearing instead of decorative.

## AI function and guard — 5:30 to 6:45

[Show `ai_review.py` and the saved artifacts.]

The AI call is explicit. Nothing is sent automatically. The user presses Run, and the app sends the displayed context and retained evidence to Purdue. The key is entered for the session and is not saved in the project.

The context can include ELV, the core ETF portfolio, a saved custom portfolio, and the Monte Carlo summary. The AI is asked to interpret evidence, not recalculate the finance model.

The output guard checks the JSON structure, source IDs, exact quotations, assessment categories, and context. The recommendation gate remains on hold when the response contains challenges or uncertainty.

The preserved Purdue response first failed because it was inside a Markdown fence. I kept the raw response and revalidated it locally under the newer guard without making another API call. The formatting issue was corrected, but the substantive concerns kept the gate on hold.

## Testing and locked experiment — 6:45 to 8:15

[Show Reports and validation, then the test output and locked files.]

The development suite passed 17 tests. It covers the finance calculations, source parsing, custom portfolios, Monte Carlo, buffer and holdout diagnostics, AI guard behavior, invalid inputs, all nine pages, old-session settings migration, and an isolated copy run.

That is separate from my locked experiment. I committed the prediction before running the changed case, with AI closed.

At the 13-percent target, the entered portfolio failed the volatility rule, but a feasible lower-risk grid alternative remained. At the 16-percent target, no grid portfolio satisfied both the return and volatility rules. The exact predicted weights did not appear, so the result was not presented as a success. The actual finding was that feasibility disappeared when the target increased.

## Reproduction and limits — 8:15 to 9:00

[Show the visible report and validation record.]

The settings, results, source hashes, AI artifacts, and failure checks are preserved so another person can inspect the workflow.

The remaining limits are important: insurer distributable capital is not established; current combined return and risk are not claimed; liquidity, taxes, implementation costs, and realized performance are not validated; and the historical estimates are not guarantees.

My technical conclusion is that the system is reproducible and useful for paper research, but it should authorize no new capital and defer approval for decision use.
