# Validation and AI-use record

**Working record — December 10, 2026.** The initial integrated application and automated development checks have run. One real Purdue GenAI Studio request completed on December 6, 2026 at 10:42 p.m. EST (timestamped `2026-12-07T03:42:30Z`). The response, my qualified challenge, and my final personal review are preserved in the artifacts below. The locked experiment's prediction and run artifacts are preserved, and I confirmed that AI was closed during both runs. Exact execution timestamps were not recorded; approximate times are disclosed in the results record. No synthetic response is represented as a real model call.

## Sources, reuse, and as-of boundary

The unchanged [capstone brief](../sources/Assignment.md) and [submission architecture](../sources/Submission-Architecture.md) control this package. [Integration plan](integration-plan.md) identifies candidate prior code. Copied files, hashes and edits are recorded in `sources/reuse-manifest.json`. Version 0.1.0 preserves the corporate and investment engines and adds the watchlist, custom portfolio, historical-bootstrap Monte Carlo, and guarded integration modules.

| Evidence | Source/location | As-of and availability date | Units and validation | Status |
|---|---|---|---|---|
| Corporate inputs | `corporate/research/SOURCES.json` | 2025-12-31 valuation; 2026-02-06 filing | USD millions; accounting/source mappings | Retained retrospective model |
| Market/reference inputs | `investment/sources/market/manifest.json` | November 23, 2026 decision; downloaded November 22 | USD adjusted prices, rate in decimal fractions, source hashes | Retained; not date-aligned with corporate valuation |
| Portfolio mandate | PENDING student review | PENDING | PENDING | Proposed only |
| Evidence supplied to AI | `sources/review-evidence.json` | Retained prior-project analyst notes | Source IDs and exact quotes; not verified filing excerpts | Actual request and raw response retained; guard v2 revalidation PASS; gate HOLD |

**Valuation-method boundary:** ELV is a regulated insurer, so the retained model uses company-specific FCFE and cost of equity instead of forcing a generic FCFF/WACC enterprise bridge. Consolidated FCFE is a proxy and does not establish statutory capital or parent-distributable cash. The current Capstone brief does not require FCFF/WACC; the older Project 1 brief did, and instructor acceptance of this reused ELV architecture remains unresolved.

## Development checks

| Check | Required preserved evidence | Actual result |
|---|---|---|
| Numerical and financial logic | `tests/test_system.py`; known perpetuity value; NumPy return/covariance reconciliation | PASS |
| Material integration | Known corporate downside → loss budget → position cap/funding | PASS; see `outputs/development-checks.txt` |
| Cross-component failure | `outputs/cross-component-test.json`; corporate cash error and incompatible date | PASS; sizing withheld; valid state recovers |
| AI output guard | Synthetic fixtures plus `outputs/ai-review/2026-12-06-purdue-revalidated.json` | PASS for development fixtures and the saved Purdue response after local guard-v2 revalidation; gate HOLD because findings include challenges/uncertainty. Current context can also include saved custom-portfolio and Monte Carlo summaries. |
| Manual protocol | API failure, exact prompt, pasted output, same validation | NOT RUN; applicable if API fails |
| Clean startup and reproduction | Isolated folder copy runs `run.py` without sibling projects or network | Automated isolated-copy PASS; user-confirmed clean-user app walkthrough completed on December 10, 2026. Exact machine and dependency-install details were not recorded. |
| App usability | Streamlit AppTest: all nine pages, corporate control, custom portfolio test, Monte Carlo run, failure diagnostic | PASS for tested interactions |

These checks are separate from my locked experiment. I preserve failed checks and corrections rather than recording only final passes.

## AI disclosure

| Date | Tool/model | Use | Disposition and limits |
|---|---|---|---|
| 2026-12-06 | OpenAI GPT-6 through Codex | Read supplied briefs and prior projects; proposed reuse; organized document templates | I kept the implementation plan and reviewed the resulting files; no financial execution or locked prediction was delegated. |
| 2026-12-06 | Purdue GenAI Studio, `gemma4:26b-a4b` | Interpret retained analyst notes against valuation and portfolio assumptions | I retained the original response with its guard failure, revalidated it locally under guard v2, and qualified the investment-income-as-cash finding. The recommendation gate remains HOLD. |
| 2026-12-10 | OpenAI GPT-6 through Codex | Incorporated Project 2 feedback into the portfolio diagnostics, ownership language, validation record, and submission preparation | I kept the sized-buffer and holdout changes after tests passed; I did not invent repository/video links or final public-access evidence. |

Record later material interactions with dates, model identity as exposed, inputs, output artifact, and whether accepted, qualified, corrected, or rejected. The manifest must point to the implemented file/function and this record.

## Key prompts, two-system comparison, and reflection

The exact Purdue prompt is preserved in `outputs/ai-review/2026-12-06-purdue-revalidated.json` and is also downloadable from the AI evidence-review page. In substance, I asked Purdue GenAI to review every retained evidence source, return one structured finding per source, quote only contiguous source text, classify each finding as supports, challenges, or uncertain, explain the relevance without numeric claims, and avoid invented facts or trading instructions. I verified the response locally against the retained source IDs, quotations, schema, context hash and guard rules.

My Codex prompt sequence was implementation-focused: combine the corporate and investment projects into a runnable Capstone, add the saved lowest-risk 10-point-grid Monte Carlo workflow, update the AI context to cover ELV, the core portfolio, custom portfolios and Monte Carlo results, run the tests, and update the required documentation. I accepted code and draft suggestions only after checking them against the assignment brief, existing model outputs, source hashes and automated tests. I rejected or changed any wording that claimed a forecast, current combined risk, statutory capital, or completed submission evidence without support.

The two independent system outputs had different jobs. Codex/GPT-6 helped implement and organize the deterministic workflow; Purdue GenAI reviewed the retained assumptions and produced source-linked challenges. They agreed that date alignment, combined portfolio risk, liquidity, costs and insurer distributable capital remain unresolved. Purdue added specific challenges about investment income, statutory or parent-distributable cash, recurring instrument losses, tax normalization and depreciation scope; I qualified those issues rather than allowing the model to treat them as settled. The comparison is evidence of complementary outputs, not permission to delegate the final decision to either system.

Reflection: Codex was useful for connecting modules, exposing repeated documentation inconsistencies and writing regression tests, but it required my review to avoid stale or overly confident status language. Purdue was useful at surfacing omitted conditions and forcing source matching, but its first response arrived inside a Markdown fence and repeated findings, so the guard correctly failed it. Local revalidation corrected presentation only; it did not turn the AI interpretation into financial evidence.

## Development results and limits

The default report reproduces ELV value $365.24 and the original 35% BIL / 65% VTI core. Low-case ELV value $267.48 against the historical $350.55 reference gives 23.70% scenario downside and a 4.22% diagnostic cap under a 1% budget. The core's 8.61% raw estimate clears its 8.34% target by only 0.27 percentage points, below the explicitly sized 1.00 percentage-point durability buffer; the same weights pass the raw target and 12% volatility rules on the earlier retained 60-month holdout at 12.24% net return and 10.24% volatility. The revalidated Purdue response has a PASS output guard but a HOLD recommendation gate because it contains challenges and uncertainty; capital authorization remains zero.

The automated suite exercises persistent watchlist deduplication/removal, custom-portfolio agreement with the original engine, deterministic historical-bootstrap Monte Carlo output, the return-durability buffer, the earlier-period holdout, single-ticker analysis, invalid weights/missing prices, provider response parsing, source hash failure, legacy-settings migration, and an isolated clean-copy run. The latest development run passed 17 tests. The shared date and cash failures are preserved separately.

The Purdue key was entered only into the local app's password field and was never saved in source, repository, or exported evidence. The request used `gemma4:26b-a4b`; no second Purdue API request was needed. The SEC User-Agent is still not configured, and new SEC retrieval and live market retrieval have not been verified. SEC parsing is exercised against retained NVDA facts; market parsing against retained VTI data. My source review and judgment remain separate from the AI output. My locked scenario's prediction and run artifacts, including the AI-off confirmation, are preserved below; exact execution timestamps were not recorded and approximate times are disclosed.

The local server initially failed because the sandbox prohibited binding its listening socket. The same launch command succeeded after platform approval and started at `http://127.0.0.1:8523`. This was an environment permission issue, not a finance-model failure. The latest automated run passed 17 tests, including the Monte Carlo engine, buffer/holdout diagnostics, legacy-settings migration and interface path; details are retained in the test output.

## Actual AI-output challenge

- Exact prompt and retained source inputs: `outputs/ai-review/2026-12-06-purdue-revalidated.json` (the prompt, context hash, and source IDs are preserved). The original response is retained at `outputs/ai-review/2026-12-06-purdue-original.json`.
- Raw AI output, model, route, and timestamp: the original artifact preserves the raw markdown-fenced response, model `gemma4:26b-a4b`, route `Purdue API`, and timestamp `2026-12-07T03:42:30.327880+00:00`.
- Specific claims raised: the response challenged whether the cash floor establishes statutory or distributable capital; whether investment income can be treated as cash; whether financial-instrument losses can be assumed nonrecurring; whether the 24% tax normalization is supported; whether depreciation and amortization scope reconciles; whether legal/other adjustments are audited; and whether the portfolio evidence supports realized performance, risk compensation, liquidity, turnover, taxes, and implementation cost.
- Independent check used: compare the quoted notes with `corporate/MODEL_GUIDE.md`, `corporate/model.py`, `docs/decision-memo.md`, and the retained source manifest. The concerns align with limitations already disclosed in those files. This confirms the concerns are relevant to the assumptions; it does not establish the underlying financial facts or make the AI interpretation correct.
- My disposition: **Qualified.** In the reviewed artifact (`outputs/ai-review/2026-12-06-purdue-reviewed.json`), I wrote: “I reviewed the assumption that $2.194 billion of investment income, less $398 million of equity-method earnings, leaves $1.796 billion that can be treated as cash. The arithmetic is clear, but the economic interpretation is not proven. Investment income may include accruals, valuation changes, or funds that are not distributable by regulated subsidiaries. I therefore qualify this assumption rather than reject the entire model. The valuation remains conditional, the action stays watch/defer, and no capital is authorized until cash conversion and parent-distribution evidence are verified.” The local revalidation corrected only the response presentation (the model returned a markdown fence and multiple findings per source); it did not make a second API call or alter the model's claims.
- Effect on the decision: because the findings include `challenges` and `uncertain` assessments, `effective_gate` remains `HOLD`. The integrated recommendation stays `DEFER`, the paper ELV diagnostic cap remains 4.22%, and capital authorized remains 0%. I reviewed and qualified the material investment-income-as-cash finding on December 8, 2026.
- Preserved before/after evidence: original first-pass artifact (`guard: FAIL`, guard v1) and revalidated artifact (`guard: PASS`, guard v2, `gate: HOLD`) are both retained. The validation history records the initial guard error.

This records one completed personal qualification and my final personal review. I should retain any stronger primary-source check used for final submission. The locked record is complete with approximate execution times disclosed; final submission links and delivery evidence remain.

## Final personal review confirmation

On December 8, 2026, I confirmed the following:

- I fully agree with the recommendation to authorize no new capital, keep ELV as a paper scenario, and defer approval.
- I agree with the qualified interpretation that the investment-income arithmetic is clear but its treatment as cash distributable to the parent is not proven.
- I accept responsibility for the final analysis and decision and accept the disclosed use of Codex/OpenAI GPT-6 for implementation, testing, and drafting and Purdue GenAI Studio `gemma4:26b-a4b` for the retained evidence review.
- I agree that the retrospective dates, failed durability buffer, lack of validated combined-portfolio risk, and incomplete liquidity, tax, cost, and realized-performance evidence are material limitations.

## Locked Changed-Input Record

**Status: LOCKED RECORD COMPLETE; APPROXIMATE EXECUTION TIMES DISCLOSED.** The original prediction is in [`docs/Locked-prediction.md`](Locked-prediction.md), and the factual reconciliation is in [`docs/Locked-prediction-results.md`](Locked-prediction-results.md). The old Project 2 after-run comparison is not used as this record.

### Required sequence

1. Stabilize the system and preserve the baseline/configuration. Establish an accessible GitHub repository.
2. With AI closed, independently select a material input change and write the prediction fields below before any assistance on that prediction or execution of the selected experiment.
3. Commit and push the human-authored prediction to GitHub. Retain its immutable commit URL/SHA and timestamp before the run. Do not edit that prediction after seeing the result.
4. Run the selected change with AI closed. Preserve actual before/after outputs, settings, model version, and run timestamp. Use a controlled execution route with no new generative-model call; if a previously validated AI artifact is held fixed, retain its hash and disclose that design.
5. Record the actual direction, decision effect, reconciliation, and failure diagnosis/explanation if the prediction differs or the action does not change. Keep the original prediction intact and add the result separately.

### Human-authored pre-run fields — leave blank until completed independently

| Field | My entry |
|---|---|
| Author and timestamp with timezone | I authored the prediction; commit `9bf290d` preserves the pre-run chronology. Exact execution timestamps were not recorded; approximate run times are disclosed below. |
| Baseline code/configuration and output reference | Code baseline `87c6f51`; baseline artifact is `outputs/locked-experiment/portfolio-test-baseline-13pct.json`. |
| Exact material input and units | Net return target in the Watchlist & portfolio test; percentage points. |
| Old value | 13% |
| New value | 16% |
| Other settings held fixed | BIL/NVDA/AAPL/PG/LQD; weights 14%/24%/24%/24%/14%; 13% volatility limit; 0.5% cost; 100% position cap; 60-month window. |
| Expected output direction and finance reasoning | See my unchanged prediction in `docs/Locked-prediction.md`; the expected shift was toward equities. I confirm the prediction was made with AI closed. |
| Expected action/system-decision effect and why | The immutable prediction did not record this field before the run, so I do not backfill it after seeing the result. This remains a documented limitation of the locked record. |
| Prediction GitHub commit URL/SHA | `9bf290d` on `origin/main`. |
| Evidence that push/commit preceded execution | Prediction commit `9bf290d` precedes result-artifact commit `bd3f98e` in the repository history. Exact execution timestamps were not recorded. |
| AI-off confirmation | I confirm AI was closed during both runs; recorded December 8, 2026. |

### After-run fields

| Field | My entry / actual artifact |
|---|---|
| Run timestamp, code commit, and exact configuration | Exact execution timestamps were not recorded. My approximate times in Eastern Standard Time: baseline 13% run on December 7, 2026 at about 1:41 a.m.; changed 16% run on December 7, 2026 at about 1:50 p.m. Raw artifacts were preserved at result commit `bd3f98e`; configuration and data hash are recorded in `docs/Locked-prediction-results.md`. |
| Evidence AI was closed / fixed AI artifact if applicable | I confirm AI was closed during both runs; no new generative-model call was made for the experiment. |
| Before output and material values | 13% target: entered weights net 16.856%, volatility 17.245%, failed volatility rule; lowest-risk grid was BIL 60%/NVDA 20%/AAPL 10%/PG 10%/LQD 0%, net 13.145%, volatility 11.626%, feasible. |
| After output and material values | 16% target: entered weights net 16.856%, volatility 17.245%, failed volatility rule; no lowest-risk grid portfolio was feasible. |
| Actual direction | Feasible lowest-risk grid alternative changed to no feasible grid alternative. The predicted exact weights did not appear. |
| Actual action/system-decision effect | System decision remained `REVISE` for the entered weights in both runs; the 16% target eliminated the feasible grid alternative. |
| Reconciliation to the unchanged prediction | Full factual reconciliation is in `docs/Locked-prediction-results.md`. |
| Supported diagnosis if unexpected or action unchanged | Holding the 13% volatility limit fixed while raising the return target made the joint constraints infeasible on the 10-point grid; entered weights were unchanged by design. |
| Result artifact GitHub URL/SHA | `bd3f98e` on `origin/main`; raw JSON artifacts are under `outputs/locked-experiment/`. |

The final Brightspace validation attachment must contain the complete record, not only links to blank fields. Include links to the immutable original prediction and actual outputs as supporting evidence.

## Final freeze

My review/ownership confirmation: CONFIRMED on December 8, 2026. Locked experiment and AI-off confirmation: COMPLETE; exact execution timestamps unavailable and disclosed as approximate. Final code/evidence SHA: PENDING. Repository/video access check: PENDING. Matching Brightspace Markdown attachment and receipt: PENDING.
