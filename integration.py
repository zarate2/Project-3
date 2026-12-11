"""Connect the reused engines through an explicitly hypothetical ELV loss budget."""
from copy import deepcopy
from datetime import datetime, timezone
from math import isfinite
from corporate import model as corporate
from investment import model as investment

VERSION = '0.1.0'
POLICY = {'requested_weight': .05, 'position_cap': .10, 'loss_budget': .01,
          'reference_price': 350.55, 'reference_date': '2025-12-31',
          'valuation_date': '2025-12-31'}


def validate_policy(policy):
    if set(policy) != set(POLICY):
        raise ValueError('Missing or unknown integration policy fields.')
    for key in ('requested_weight', 'position_cap', 'loss_budget'):
        value = policy[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or not 0 <= value <= 1:
            raise ValueError(key + ' must be a decimal fraction between zero and one.')
    price = policy['reference_price']
    if isinstance(price, bool) or not isinstance(price, (int, float)) or not isfinite(price) or price <= 0:
        raise ValueError('Reference price must be finite and positive.')
    for key in ('reference_date', 'valuation_date'):
        if not isinstance(policy[key], str):
            raise ValueError('Dates must be ISO date strings.')
        datetime.strptime(policy[key], '%Y-%m-%d')


def connect(current, downside, portfolio, policy=None, ai_gate='PENDING'):
    """No AI call; reproducible and suitable for an AI-closed execution route."""
    p = deepcopy(POLICY if policy is None else policy)
    validate_policy(p)
    if ai_gate not in ('PENDING', 'HOLD', 'REVIEWED'):
        raise ValueError('Invalid AI review gate.')
    errors = []
    if not current['valid'] or not downside['valid']:
        errors.append('Corporate accounting/liquidity checks failed; valuation cannot cross the bridge.')
    if p['valuation_date'] != corporate.metadata()['valuation_date'] or p['reference_date'] != p['valuation_date']:
        errors.append('Shared valuation/reference dates disagree with the corporate model.')
    selected = portfolio['portfolios']['Constrained portfolio']
    if selected is None:
        errors.append('No feasible ETF core under the selected mandate.')
    loss = allowed = stress_value = None
    candidate = None
    if not errors:
        # Include the selected scenario in the downside envelope: a worse user case
        # cannot be discarded in favor of the saved Low case.
        stress_value = min(current['valuation']['per_share'], downside['valuation']['per_share'])
        loss = min(1., max(0., 1. - stress_value / p['reference_price']))
        allowed = min(p['position_cap'], p['loss_budget'] / loss) if loss else p['position_cap']
        weight = min(p['requested_weight'], allowed)
        candidate = {ticker: (1-weight)*w for ticker, w in zip(portfolio['config']['tickers'], selected['weights'])}
        candidate['ELV'] = weight
    action = ('WITHHOLD integrated sizing: ' + ' '.join(errors)) if errors else (
        'REVISE requested ELV weight for paper research.' if p['requested_weight'] > allowed + 1e-12
        else 'Retain requested ELV weight as a paper scenario only.')
    review_reasons = []
    if ai_gate != 'REVIEWED':
        review_reasons.append('Required AI evidence review is pending or on hold.')
    # Dates are not silently relabelled as a common information set. The bridge is
    # a historical shock applied to hypothetical weights, never a current trade.
    review_reasons.extend([
        'Corporate valuation and ETF estimation dates differ; this is a historical illustration.',
        'Combined ELV/ETF returns, covariance, costs, and liquidity have not been validated.',
        'Insurer distributable capital and the final mandate require human review.',
    ])
    if portfolio.get('buffer_status') != 'PASS':
        review_reasons.append('The selected ETF core does not clear its sized return-durability buffer; the raw historical estimate is not a forward forecast.')
    if portfolio.get('holdout_validation', {}).get('status') != 'PASS':
        review_reasons.append('The selected ETF core does not pass the earlier-period holdout check, or a separate holdout is unavailable.')
    if not errors and ai_gate != 'REVIEWED':
        action = 'HOLD integrated recommendation pending AI evidence review; sizing below is a diagnostic only.'
    return {'policy': p, 'valid': not errors, 'errors': errors, 'stress_value_per_share': stress_value,
            'scenario_loss_fraction': loss, 'max_elv_weight': allowed,
            'requested_scenario_loss': None if loss is None else p['requested_weight']*loss,
            'candidate_scenario_loss': None if candidate is None else candidate['ELV']*loss,
            'illustrative_weights': candidate, 'funding': 'Scale all ETF core weights proportionately to fund ELV.',
            'combined_return': None, 'combined_volatility': None, 'capital_authorized': 0,
            'action': action, 'system_verdict': 'REVISE' if errors else 'DEFER',
            'ai_gate': ai_gate, 'review_reasons': review_reasons,
            'scope': 'Hypothetical exposure budget; scenario loss is not a maximum loss or a probability.',
            'reversal_triggers': ['Refresh/align source dates before a current decision.',
                                  'Validate extended-portfolio risk, costs and liquidity.',
                                  'Resolve AI challenges and document personal review.',
                                  'Recompute or stop on corporate-check, source-integrity or mandate failure.']}


def build(corporate_inputs=None, portfolio_config=None, policy=None, fault=None, ai_gate='PENDING'):
    current = corporate.run(corporate_inputs, fault)
    low = corporate.run(dict(corporate.BASE, **corporate.SCENARIOS['Low']))
    portfolio = investment.calculate(portfolio_config)
    return {'version': VERSION, 'generated_utc': datetime.now(timezone.utc).isoformat(),
            'corporate': current, 'corporate_downside': low, 'corporate_metadata': corporate.metadata(),
            'portfolio': portfolio, 'integration': connect(current, low, portfolio, policy, ai_gate)}
