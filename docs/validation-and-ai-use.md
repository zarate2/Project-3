# Validation and AI-use record

**Working record — December 6, 2026.** The initial integrated application and automated development checks have run. One real Purdue GenAI Studio request completed on December 6, 2026 at 10:42 p.m. EST (timestamped `2026-12-07T03:42:30Z`). The response and one qualified student challenge are preserved in the artifacts below. The human locked experiment and final ownership confirmation remain pending. No synthetic response is represented as a real model call.

## Sources, reuse, and as-of boundary

The unchanged [capstone brief](../sources/Assignment.md) and [submission architecture](../sources/Submission-Architecture.md) control this package. [Integration plan](integration-plan.md) identifies candidate prior code. Copied files, hashes and edits are recorded in `sources/reuse-manifest.json`. Version 0.1.0 preserves the corporate and investment engines and adds the watchlist, custom portfolio and guarded integration modules.

| Evidence | Source/location | As-of and availability date | Units and validation | Status |
|---|---|---|---|---|
| Corporate inputs | `corporate/research/SOURCES.json` | 2025-12-31 valuation; 2026-02-06 filing | USD millions; accounting/source mappings | Retained retrospective model |
| Market/reference inputs | `investment/sources/market/manifest.json` | November 23, 2026 decision; downloaded November 22 | USD adjusted prices, rate in decimal fractions, source hashes | Retained; not date-aligned with corporate valuation |
| Portfolio mandate | PENDING student review | PENDING | PENDING | Proposed only |
| Evidence supplied to AI | `sources/review-evidence.json` | Retained prior-project analyst notes | Source IDs and exact quotes; not verified filing excerpts | Actual request and raw response retained; guard v2 revalidation PASS; gate HOLD |

## Development checks

| Check | Required preserved evidence | Actual result |
|---|---|---|
| Numerical and financial logic | `tests/test_system.py`; known perpetuity value; NumPy return/covariance reconciliation | PASS |
| Material integration | Known corporate downside → loss budget → position cap/funding | PASS; see `outputs/development-checks.txt` |
| Cross-component failure | `outputs/cross-component-test.json`; corporate cash error and incompatible date | PASS; sizing withheld; valid state recovers |
| AI output guard | Synthetic fixtures plus `outputs/ai-review/2026-12-06-purdue-revalidated.json` | PASS for development fixtures and the saved Purdue response after local guard-v2 revalidation; gate HOLD because findings include challenges/uncertainty |
| Manual protocol | API failure, exact prompt, pasted output, same validation | NOT RUN; applicable if API fails |
| Clean startup and reproduction | Isolated folder copy runs `run.py` without sibling projects or network | PASS; dependency installation in a new environment not retested |
| App usability | Streamlit AppTest: all eight pages, corporate control, custom portfolio test, failure diagnostic | PASS for tested interactions |

These checks are separate from the student-owned locked experiment. Preserve failed checks and corrections rather than recording only final passes.

## AI disclosure

| Date | Tool/model | Use | Disposition and limits |
|---|---|---|---|
| 2026-12-06 | OpenAI GPT-6 through Codex | Read supplied briefs and prior projects; proposed reuse; organized document templates | AI-assisted planning. No financial execution or student-owned prediction. |
| 2026-12-06 | Purdue GenAI Studio, `gemma4:26b-a4b` | Interpret retained analyst notes against valuation and portfolio assumptions | One account-backed request completed. The original response is retained with its initial guard failure; the same response was revalidated locally under guard v2 and passed. The student qualified the investment-income-as-cash finding; the recommendation gate remains HOLD. |

Record later material interactions with dates, model identity as exposed, inputs, output artifact, and whether accepted, qualified, corrected, or rejected. The manifest must point to the implemented file/function and this record.

## Development results and limits

The default report reproduces ELV value $365.24 and the original 35% BIL / 65% VTI core. Low-case ELV value $267.48 against the historical $350.55 reference gives 23.70% scenario downside and a 4.22% diagnostic cap under a 1% budget. The revalidated Purdue response has a PASS output guard but a HOLD recommendation gate because it contains challenges and uncertainty; capital authorization remains zero.

The automated suite exercises persistent watchlist deduplication/removal, custom-portfolio agreement with the original engine, single-ticker analysis, invalid weights/missing prices, provider response parsing, source hash failure, and an independent clean-copy run. See the actual test log for the final count and time. The shared date and cash failures are preserved separately.

The Purdue key was entered only into the local app's password field and was never saved in source, repository, or exported evidence. The request used `gemma4:26b-a4b`; no second API request was needed. The SEC User-Agent is still not configured, and new SEC retrieval and live market retrieval have not been verified. SEC parsing is exercised against retained NVDA facts; market parsing against retained VTI data. Actual source review and student judgment remain separate work. No student-selected locked scenario has been run.

The local server initially failed because the sandbox prohibited binding its listening socket. The same launch command succeeded after platform approval and started at `http://127.0.0.1:8523`. This was an environment permission issue, not a finance-model failure. The final automated run passed 13 checks; details are retained in `outputs/development-checks.txt`.

## Actual AI-output challenge

- Exact prompt and retained source inputs: `outputs/ai-review/2026-12-06-purdue-revalidated.json` (the prompt, context hash, and source IDs are preserved). The original response is retained at `outputs/ai-review/2026-12-06-purdue-original.json`.
- Raw AI output, model, route, and timestamp: the original artifact preserves the raw markdown-fenced response, model `gemma4:26b-a4b`, route `Purdue API`, and timestamp `2026-12-07T03:42:30.327880+00:00`.
- Specific claims raised: the response challenged whether the cash floor establishes statutory or distributable capital; whether investment income can be treated as cash; whether financial-instrument losses can be assumed nonrecurring; whether the 24% tax normalization is supported; whether depreciation and amortization scope reconciles; whether legal/other adjustments are audited; and whether the portfolio evidence supports realized performance, risk compensation, liquidity, turnover, taxes, and implementation cost.
- Independent check used: compare the quoted notes with `corporate/MODEL_GUIDE.md`, `corporate/model.py`, `docs/decision-memo.md`, and the retained source manifest. The concerns align with limitations already disclosed in those files. This confirms the concerns are relevant to the assumptions; it does not establish the underlying financial facts or make the AI interpretation correct.
- Student disposition: **Qualified.** In the reviewed artifact (`outputs/ai-review/2026-12-06-purdue-reviewed.json`), the student wrote: “I reviewed the assumption that $2.194 billion of investment income, less $398 million of equity-method earnings, leaves $1.796 billion that can be treated as cash. The arithmetic is clear, but the economic interpretation is not proven. Investment income may include accruals, valuation changes, or funds that are not distributable by regulated subsidiaries. I therefore qualify this assumption rather than reject the entire model. The valuation remains conditional, the action stays watch/defer, and no capital is authorized until cash conversion and parent-distribution evidence are verified.” The local revalidation corrected only the response presentation (the model returned a markdown fence and multiple findings per source); it did not make a second API call or alter the model's claims.
- Effect on the decision: because the findings include `challenges` and `uncertain` assessments, `effective_gate` remains `HOLD`. The integrated recommendation stays `DEFER`, the paper ELV diagnostic cap remains 4.22%, and capital authorized remains 0% until the student reviews and documents a response.
- Preserved before/after evidence: original first-pass artifact (`guard: FAIL`, guard v1) and revalidated artifact (`guard: PASS`, guard v2, `gate: HOLD`) are both retained. The validation history records the initial guard error.

This records one completed personal qualification. The student should retain any stronger primary-source check used for final submission and must still complete the locked changed-input experiment and final ownership confirmation.

## Locked Changed-Input Record

**Status: NOT STARTED.** This is a blank administrative template. No prediction, parameter selection, expected direction, or diagnosis has been supplied by AI. The old Project 2 after-run comparison does not satisfy this new record.

### Required sequence

1. Stabilize the system and preserve the baseline/configuration. Establish an accessible GitHub repository.
2. With AI closed, independently select a material input change and write the prediction fields below before any assistance on that prediction or execution of the selected experiment.
3. Commit and push the human-authored prediction to GitHub. Retain its immutable commit URL/SHA and timestamp before the run. Do not edit that prediction after seeing the result.
4. Run the selected change with AI closed. Preserve actual before/after outputs, settings, model version, and run timestamp. Use a controlled execution route with no new generative-model call; if a previously validated AI artifact is held fixed, retain its hash and disclose that design.
5. Record the actual direction, decision effect, reconciliation, and failure diagnosis/explanation if the prediction differs or the action does not change. Keep the original prediction intact and add the result separately.

### Human-authored pre-run fields — leave blank until completed independently

| Field | Student entry |
|---|---|
| Author and timestamp with timezone | PENDING |
| Baseline code/configuration and output reference | PENDING |
| Exact material input and units | PENDING |
| Old value | PENDING |
| New value | PENDING |
| Other settings held fixed | PENDING |
| Expected output direction and finance reasoning | PENDING — human authored, AI off |
| Expected action/system-decision effect and why | PENDING — human authored, AI off |
| Prediction GitHub commit URL/SHA | PENDING |
| Evidence that push/commit preceded execution | PENDING |
| AI-off confirmation | PENDING — student's truthful account |

### After-run fields

| Field | Student entry / actual artifact |
|---|---|
| Run timestamp, code commit, and exact configuration | PENDING |
| Evidence AI was closed / fixed AI artifact if applicable | PENDING |
| Before output and material values | PENDING |
| After output and material values | PENDING |
| Actual direction | PENDING |
| Actual action/system-decision effect | PENDING |
| Reconciliation to the unchanged prediction | PENDING |
| Supported diagnosis if unexpected or action unchanged | PENDING |
| Result artifact GitHub URL/SHA | PENDING |

The final Brightspace validation attachment must contain the complete record, not only links to blank fields. Include links to the immutable original prediction and actual outputs as supporting evidence.

## Final freeze

Student review/ownership confirmation: PENDING. Final code/evidence SHA: PENDING. Repository/video access check: PENDING. Matching Brightspace Markdown attachment and receipt: PENDING.
