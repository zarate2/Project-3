AI disclosure: OpenAI GPT-6 through Codex assisted the implementation, testing, and drafting of this project. The application includes a Purdue GenAI Studio evidence-review component, and one real response from `gemma4:26b-a4b` plus a qualified student review are preserved.

Ownership and purpose: the student is responsible for the analysis and decision; final personal review and ownership confirmation remain pending. For education, not investment advice.

# From a company model to a portfolio decision

A company can look attractive in a valuation model and still be an unsuitable portfolio position. Its downside may exceed a loss budget, its data may be out of date, or its apparent cash generation may depend on assumptions that need more evidence. This capstone brings those questions into one application. Its intended user is an analyst preparing a committee decision, with the ability to follow a company from initial research into a portfolio experiment.

The project starts with two existing tools. Project 1 supplied an Elevance Health workbench with linked financial statements, operating assumptions, equity cash-flow valuation, scenarios, sensitivity analysis, peer references, and a reverse DCF. Project 2 supplied a portfolio engine that compares baseline allocations with a constrained portfolio under a Treasury-relative return target and risk limits. The capstone preserves those capabilities rather than replacing them with a new collection of unexplained numbers.

## A research workflow that remembers the companies

The interface now supports entering a ticker, reviewing annual SEC facts, saving the ticker to a local watchlist, and sending favorites into a portfolio workspace. The portfolio lab accepts selected stock or ETF tickers, complete adjusted-price histories, and chosen weights. It compares those weights with equal weighting, inverse-volatility weighting, and a constrained allocation search. Saved reports carry the assumptions and source information needed to revisit the result.

The distinction between a screen and a valuation matters. ELV retains its detailed company-specific model. Other tickers receive a business-quality screen and a generic owner-earnings DCF using annual facts such as cash flow, capital spending, earnings, equity and disclosed shares. A company that passes becomes a research candidate; it does not automatically become a buy. Price, valuation method, industry economics, and investment risks still need analysis. Reusing an insurer's assumptions under another ticker would produce an answer with the wrong foundation.

## The connection that changes a decision

The integrated workflow passes corporate downside into a position-size limit. In the retained ELV example, the Low-case value is approximately $267.48 per share against a $350.55 historical reference. That implies a modeled scenario decline of about 23.70%. With an illustrative one-percent portfolio loss budget for that scenario, the computed ELV cap is about 4.22%. A requested five-percent position would exceed the budget.

That result is a diagnostic, not a trading instruction. The app shows how a smaller ELV position could be funded by reducing the ETF core proportionately. It does not claim that the resulting mix has the same return or volatility as the original ETF portfolio. The corporate valuation and ETF information sets have different dates, and the scenario does not represent a current combined forecast or a maximum possible loss.

## AI has a specific job and a boundary

The required AI component interprets evidence about the assumptions supporting the decision. Its proposed contribution is language-based judgment: identifying a tension between an operating assumption, a capital limitation, and the investment conclusion. Ordinary calculations remain in deterministic Python code.

The implemented Purdue interface preserves the exact prompt, evidence, model identity, response, and validation result. Its guard requires known source identifiers, quotations that match retained text, and allowed assessment categories. A change to the financial context invalidates the earlier review. A material challenge or uncertainty holds the recommendation. Human review remains necessary because a matching quotation cannot prove that an interpretation is sound.

The evidence bundle contains retained analyst notes, one real Purdue response, and a qualified student review. The original response is preserved with its initial guard failure, and local guard-v2 revalidation passes while keeping the recommendation gate on HOLD. Stronger primary-source review and the locked ownership experiment remain outstanding. The test suite uses clearly labeled synthetic responses to verify the plumbing; those fixtures are not represented as actual AI work.

## Testing trust, not just output

The development checks preserve the prior financial results, independently reconcile portfolio arithmetic, and test the sizing relationship against a known answer. A deliberately broken corporate cash balance causes valuation failure and withholds the downstream position calculation. A mismatched shared reference date also stops the bridge. Restoring valid inputs restores the calculation.

An isolated copy reproduces the default report, and interface checks exercise all eight workspaces. The student's separate AI-off prediction, pre-run GitHub commit, and changed-input execution still need to occur in the required order. Automated checks do not substitute for that ownership evidence.

## The current committee ask

The development recommendation is to continue paper research, authorize no capital, and defer approval of the system for decision use. Reconsideration requires the student's documented response to the guarded AI review, personal judgment, appropriate dated sources, and evidence about combined risk, costs, liquidity, and implementation. The system should revise or stop when its inputs fail or its financial constraints are breached.

The working [README](../README.md), [decision memo](decision-memo.md), and [validation record](validation-and-ai-use.md) make the current scope inspectable. Final GitHub and video links will be added before submission. Public publication of this draft is optional; the evidence behind its claims is the priority.
