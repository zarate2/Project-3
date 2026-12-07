# Locked prediction results

Prediction source: [`docs/Locked-prediction.md`](Locked-prediction.md), committed before these runs at `9bf290d`.

Student-reported approximate run times, Eastern Standard Time: baseline 13% run on December 7, 2026 at about 1:41 a.m.; changed 16% run on December 7, 2026 at about 1:50 p.m.

## Controlled settings

Both runs used the same five securities and entered weights:

| Ticker | Weight |
|---|---:|
| BIL | 14% |
| NVDA | 24% |
| AAPL | 24% |
| PG | 24% |
| LQD | 14% |

The annual volatility limit was 13%, additional annual cost was 0.5%, maximum single position was 100%, and the estimate window was 60 monthly returns. Both runs used the same adjusted-price history from December 2021 through November 2026; the selected-price CSV hash was `36a9b8f7094e16094202cc9d6a6fa7ae42662b6131dc003d98e598fdb4ddc347`.

## Preserved run artifacts

- Baseline at a 13% net return target: [`portfolio-test-baseline-13pct.json`](../outputs/locked-experiment/portfolio-test-baseline-13pct.json). SHA-256: `5efa1b945c85c3a598acd32e3a299651d752f9ead4814924d83a7980650b505b`.
- Changed run at a 16% net return target: [`portfolio-test-target-16pct.json`](../outputs/locked-experiment/portfolio-test-target-16pct.json). SHA-256: `832fcc2ae7377f526f03550d093ad34d9a4cc27b0fd5fd923a22cd20b25333f5`.

## Before and after

| Result | 13% target | 16% target |
|---|---:|---:|
| Entered-weight net estimate | 16.856% | 16.856% |
| Entered-weight volatility | 17.245% | 17.245% |
| Entered-weight feasibility | Fail: volatility above limit | Fail: volatility above limit |
| System decision | REVISE | REVISE |
| Lowest-risk feasible 10-point grid | BIL 60%, NVDA 20%, AAPL 10%, PG 10%, LQD 0% | None |

The baseline grid alternative had a 13.145% net estimate, 11.626% volatility, and passed all stated rules. At a 16% target, no 10-point grid portfolio passed both the return and volatility constraints. Equal-weight and inverse-volatility comparisons also failed at least one rule in both runs.

## Reconciliation to the prediction

The prediction expected the suggested weights to shift toward equities, approximately to 10%, 24%, 28%, 26%, and 12%. The exact predicted weights did not appear. Instead, increasing the target return while holding the 13% volatility limit fixed removed the feasible grid solution entirely. The observed change was therefore a feasibility change: one feasible lowest-risk grid alternative at 13% became no feasible grid alternative at 16%.

The entered weights did not change because they were held constant as the controlled input basket. The system continued to return `REVISE` because those entered weights had 17.245% estimated volatility, above the 13% limit.

## Evidence still to complete

Add the student's truthful AI-off confirmation, exact run timestamps, and the result-file GitHub commit link to the final validation record. The JSON artifacts preserve the model inputs, policy values, output comparisons, price-history hash, and source retrieval metadata.
