# Integration and reuse plan

**Version 0.1.0 implemented; I approved the direction on December 6, 2026.** The application preserves the original corporate and investment engines and adds a material scenario-sizing bridge. I also requested ticker research, persistent favorites, custom portfolio testing, and a historical-bootstrap Monte Carlo diagnostic, now present as research workflows.

## Decision and current scope

Evaluate whether to permit an ELV satellite position alongside the existing ETF portfolio under an explicit mandate. Give a separate verdict on the system's suitability for decision use: approve, revise, defer, or reject. An attractive modeled valuation must not automatically imply permission to allocate.

## Reuse inventory

| Existing component | Relevant files/functions | Proposed role and required repair |
|---|---|---|
| Project 1 ELV corporate model | `Final Ticker Project/model.py`: `run`, `equity_dcf`, `scenarios`; `elv_forecast.py`: `project` | Reuse linked forecasts, accounting checks, and scenario valuation. Preserve source provenance, FCFE definitions, and capital limitations; establish a consistent capstone as-of boundary. |
| Project 2 portfolio model | `Project 2/model.py`: `calculate`, `evaluate`; `portfolio.py`; `market_data.py` | Reuse portfolio arithmetic, mandate checks, retained-data gates, and baseline comparisons. The current model hard-codes four ETFs; an ELV extension needs explicit validation and appropriate data. |
| Prior evidence patterns | Earlier visible reports, validation records, cold-run checks | Reuse the reporting approach; rerun tests for the integrated version. Old passing tests do not prove the new integration. |

Needed code and data have been copied into this folder. `sources/reuse-manifest.json` records source/copy hashes and edits. Relative imports replace sibling-project dependencies. `company_facts.py` reuses the Project 2 SEC extractor, and the portfolio CSV estimator now accepts one to six assets while retaining its calculation formulas.

## Material connection

Proposed flow: corporate assumptions and evidence → ELV downside valuation → scenario loss relative to a compatible reference price → maximum allowed ELV position under the portfolio loss budget → committee action and system verdict.

The bridge must specify ticker, valuation/reference dates, units, source IDs, model version, scenario definition, and validity. Position sizing is a policy choice: I must review the budget and cap. A scenario loss is not a maximum possible loss or a probability estimate. Missing or incompatible inputs must withhold the integrated recommendation. Do not map ELV downside onto VTI's expected return.

If an ELV position is added to a portfolio, account for its funding source, total weights, concentration, and available risk evidence. Do not claim that a four-ETF volatility estimate describes the extended portfolio. If the evidence supports only a scenario exposure limit, label that scope precisely.

## Required generative-AI component

Implemented file/function: `ai_review.py::review_evidence`. Output guards: `validate_output` and `effective_gate`. One account-backed call using `gemma4:26b-a4b` and a qualified student review are preserved under `outputs/ai-review/`; the gate remains HOLD.

Use Purdue GenAI Studio to interpret retained evidence notes and identify whether narrative risks contradict the operating assumptions supporting the proposed position. This language-based evidence review must affect a documented review/hold condition; a cosmetic summary of numbers is insufficient.

The code retains the exact prompt, model ID, source excerpts, raw output, timestamp, and disposition. Proposed guards require a structured response, allowed categories, valid source IDs, quotations that match retained text, and numeric claims that agree with computed evidence. I review whether the interpretation is supported; syntactic validity alone cannot establish truth. Unsupported, unavailable, or invalid review output must not silently permit a position. One actual qualified output and my ownership confirmation are preserved; the locked record's AI-off confirmation remains separate.

If the API fails, export the same prompt for the assignment's manual protocol, import the actual pasted response, and apply the same guards. Record the failure and manual provenance. Never label fabricated or canned output as a model response.

## Cross-component development test

Use a deliberately inconsistent shared valuation/reference date or a failed corporate check. Preserve the inputs, trace the fault into the portfolio bridge, and verify that the integrated action is withheld rather than displayed as valid. Restore valid data and verify recovery. Record this separately from my AI-off changed-input experiment.

## Scope and date decisions still open

Choose either a clearly labeled retrospective common-date exercise or a sourced refresh for a new decision date. Project 1 used a December 2025 valuation with a later filing; Project 2 used late-2026 portfolio inputs. Neither combination is automatically point-in-time valid. Retain the old ELV insurer/FCFE departure in reuse disclosure without claiming instructor approval or importing an old Project 1 restriction as a new capstone rule.

## Implemented interface and boundaries

The app has nine workspaces. Committee overview can switch between ELV and saved watchlist tickers; ELV uses the corporate bridge while other tickers show their saved SEC business-quality screen. Ticker research can fetch SEC annual facts, retain source metadata and save favorites. Watchlist & portfolio persists favorites, sends them into a basket, accepts downloaded or uploaded adjusted prices, compares chosen/equal/inverse-volatility weights and a constrained ten-point grid, and saves results. Monte Carlo simulation consumes that saved lowest-risk ten-point-grid result and bootstraps complete historical monthly return rows with fixed monthly weights; it reports conditional percentiles and loss frequency without claiming a forecast. The original four-ETF screen retains its five-point grid.

Full linked-statement insurer/FCFE valuation remains ELV-specific. Other tickers receive a business-quality screen plus a generic owner-earnings DCF workbench and a deferred investment action pending appropriate company-specific evidence. This implements the user's workflow without relabeling insurer assumptions as a universal company model.

The present bridge uses a historical loss scenario, a proposed one-percent portfolio scenario budget and a ten-percent position cap. It reports diagnostic sizing while withholding investment authorization. Corporate and portfolio dates differ and remain labeled; no current integrated return/volatility claim is made. Before a current decision, align or refresh the evidence and validate the combined portfolio.

The initial AI evidence bundle contains retained analyst-note excerpts, with origin paths and exact text. It is explicitly not a primary-filing validation. The real Purdue response is preserved with its initial guard failure and local guard-v2 revalidation; stronger primary-source review remains a final submission task.
