AI disclosure: OpenAI GPT-6 through Codex assisted implementation, testing, and document drafting. The application includes a Purdue GenAI Studio evidence-review call. One real response from `gemma4:26b-a4b` and a qualified review are preserved; I confirmed final ownership on December 8, 2026.

Ownership and purpose: I am responsible for the analysis and decision and confirmed final personal review and ownership on December 8, 2026. For education, not investment advice.

# Capstone — Company to portfolio

**Version 0.1.0: runnable development build. Submission evidence remains incomplete.** The user approved combining Projects 1 and 2 and adding ticker research, favorites, and portfolio testing.

**Submission deadline: December 10, 2026, at 11:59 p.m. EST (UTC−05:00), confirmed on December 6.**

## Start the application

From the `Capstone` folder:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open the local address printed by Streamlit. The default workspaces use retained data without network access or API keys. Source files and code are inside this folder; the app does not depend on sibling projects.

## Workspaces

| Workspace | Implemented behavior |
|---|---|
| Committee overview | Select ELV or a saved watchlist ticker; ELV shows the corporate bridge, other tickers show their saved SEC business-quality screen |
| Ticker research | ELV workbench entry; SEC annual business-quality screens for other tickers; retained NVDA example; save favorites |
| Corporate analysis | ELV linked statements, operating controls, FCFE DCF, low/base/high cases, discount/growth grid, sensitivity, reverse DCF, peer references and checks |
| Portfolio construction | Original four-ETF mandate, equal/inverse-volatility/benchmark comparisons, minimum-volatility feasible allocation, Treasury signal and stresses |
| Watchlist & portfolio | Persistent favorites; select one to six stocks/ETFs; retained/downloaded/uploaded adjusted prices; custom weights, comparisons and constrained 10-point allocation grid; save tests |
| Monte Carlo simulation | Historical monthly bootstrap of the saved lowest-risk 10-point-grid portfolio, with configurable simulations, horizon, cost and seed |
| Integration & risk | Corporate scenario loss constrains a possible ELV position; explicit proportional funding from the ETF core |
| AI evidence review | Explicit Purdue API call or documented manual response; reviews ELV, core ETF, and any saved custom/Monte Carlo summaries with exact prompt/source quotes, output guard and context-bound review gate |
| Reports & validation | Export settings/results, reproduce offline, demonstrate corporate failure propagating into investment sizing |

For a first walkthrough: open Corporate analysis, then Portfolio construction, then Integration & risk. For favorites: enter a ticker in Ticker research, save it, open Watchlist & portfolio, send favorites to the basket, supply prices, test weights summing to 100%, and then open Monte Carlo simulation. The Monte Carlo tab uses the saved lowest-risk 10-point-grid result and is an interactive historical-bootstrap diagnostic; it is not included in the deterministic `run.py` report.

**Scope:** ELV retains the full company-specific insurer/FCFE valuation. Other tickers receive a business-quality screen plus a generic owner-earnings DCF workbench using their own SEC facts, share count and analyst inputs. That generic result is a research screen, not an automatic buy or a substitute for a company-specific valuation. Financial companies, foreign filers, and missing/custom XBRL tags may require different methods. The app never applies ELV insurer assumptions to another ticker.

**Method boundary:** Because ELV is a regulated insurer, this Capstone keeps the company-specific FCFE/cost-of-equity architecture rather than forcing a generic FCFF/WACC enterprise bridge. Consolidated FCFE is only a proxy; it does not establish statutory capital or cash distributable from regulated subsidiaries. FCFF/WACC was required by the older Project 1 brief, not by the current Capstone brief, so instructor acceptance of this reused ELV architecture remains to be confirmed.

**Portfolio durability check:** The retained 35% BIL / 65% VTI core clears the raw 8.34% historical target at 8.61%, but its 0.27 percentage-point cushion is below the explicitly sized 1.00 percentage-point durability buffer. The same weights pass the raw target and 12% volatility rules on the earlier retained 60-month holdout. These are validation diagnostics, not a forward return estimate.

## Data and accounts

- The ELV module retains the retrospective December 2025 model, later filing sources, and separately dated peer references. Source lineage: `corporate/research/SOURCES.json`.
- The original ETF module retains the November 23, 2026 information set and verifies source hashes. Source lineage: `investment/sources/market/manifest.json`.
- Live SEC downloads require a User-Agent containing your name and real email. You can set `SEC_USER_AGENT` before launch or enter the value in the session-only field on Ticker research; it is not saved to files. Annual facts and filing accessions are retained locally. [SEC API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).
- Custom price downloads request Yahoo monthly USD adjusted closes, omit the incomplete month, retain raw responses and hashes, and reject gaps. A provider failure stops the request; a sourced CSV is the alternative. The retained Yahoo response files are local validation evidence; redistribution/publication terms are not yet confirmed, so I will resolve that before publishing a public repository or replace the raw files with permitted derived inputs.
- Purdue review accepts a session-only password field and model ID in AI evidence review, or `GENAI_API_KEY` and `GENAI_MODEL` in the process environment. The session key is not written to files or included in exported evidence; Clear session API key removes it from the app session. The fixed endpoint is in `ai_review.py`; follow the [RCAC setup guide](https://docs.rcac.purdue.edu/services/genai/api/). The model ID must be available to your account. `.env.example` documents names; this application does not automatically load `.env` files. Set the variables in the terminal before launching. Never paste keys into source or chat.

`local/` stores favorites, new downloads, and saved portfolios and is excluded from Git. Download/export the evidence you intend to submit, review it, and place approved copies under `sources/` or `outputs/` with their provenance. Browser-session controls and unsaved AI responses disappear when the app restarts; the retained Purdue artifacts under `outputs/ai-review/` can be loaded again without another API call.

## Reproduce and test

From this folder, no API call occurs in these commands:

```sh
python3 run.py
python3 run.py --config capstone-settings.json --output-dir outputs/my-run
.venv/bin/python -m unittest discover -s tests -v
```

The second command uses settings exported from Reports & validation. The first creates [visible output](outputs/visible-output.md) and `outputs/results.json`. Tests cover original financial results, independent portfolio arithmetic, material sizing propagation, shared-input failures, AI guard/context handling, persistent favorites, custom portfolios, the Monte Carlo engine and tab, all UI pages, and an isolated standalone run. The network response in the AI plumbing test is a synthetic fixture, not a real AI call.

## Current recommendation and limitations

The default development result holds the integrated recommendation after the saved Purdue review and **defers system approval for decision use**. It authorizes no capital. The reference ELV scenario implies 23.70% downside, limiting a proposed 5% position to a 4.22% diagnostic cap under a 1% portfolio scenario-loss budget. These are hypothetical policy assumptions, not client instructions or a loss guarantee.

Corporate and ETF dates are deliberately visible and differ; the bridge is an historical scenario illustration, not a current combined forecast. The combined mix has no claimed return or volatility until appropriate combined data and validation are supplied. Arbitrary-stock portfolio testing is a separate historical research workspace. Insider ownership, industry suitability, capital distributions, liquidity, transaction costs, taxes and out-of-sample strategy performance are not established.

## Code and submission map

- `corporate/` and `investment/`: reused finance engines and retained source files; [reuse manifest](sources/reuse-manifest.json) identifies original hashes and changes.
- `integration.py`: shared-input contract, scenario loss budget, conditional recommendations.
- `company_facts.py`, `generic_valuation.py`, `watchlist.py`, `custom_portfolio.py`, `monte_carlo.py`, `research_ui.py`: ticker research, company-neutral valuation and portfolio workflow.
- `ai_review.py::review_evidence`: required generative-AI component; `validate_output` and `effective_gate` guard it.
- `app.py`, `run.py`, `tests/test_system.py`: UI, reproducible reporting, development checks.
- [Decision memo](docs/decision-memo.md), [validation and AI use](docs/validation-and-ai-use.md), [manifest](docs/submission-manifest.md), [next steps](docs/next-steps.md), [Project 2 feedback response](docs/project2-feedback-response.md), [development log](docs/development-log.md).

The actual Purdue response and qualified review are preserved under `outputs/ai-review/`; final policy, ownership review, and the locked experiment are confirmed, while recordings/transcripts, GitHub publication, data-redistribution clearance and Brightspace submission remain pending. See [START_HERE.md](START_HERE.md).
