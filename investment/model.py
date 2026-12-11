"""Constrained U.S. portfolio screen using a dated Treasury reference."""
from copy import deepcopy
from math import fsum, isfinite
from io import StringIO
import csv
import json
from pathlib import Path
from . import portfolio as p
from .market_data import read_market

ROOT = Path(__file__).resolve().parent
ANNOUNCEMENT = ('AI disclosure: OpenAI GPT-6 through Codex assisted with implementation, testing and drafting. '
                'I own the analysis and decision.\n\nFor education, not investment advice.')
DECISION = ('PAPER RESEARCH ONLY; authorize 0% new capital. Reconsider only after the assumptions, '
            'durability buffer, holdout evidence, performance, costs, liquidity and implementation evidence are reviewed.')
REJECT = 'REJECT this scenario: no feasible allocation meets the return target and risk limits; do not relax the rules automatically.'
DEPLOYMENT_GAPS = ['student and committee review', 'independent performance evaluation',
                   'observed costs, liquidity and implementation evidence']


def load_config():
    return json.loads((ROOT / 'config.json').read_text())


def with_defaults(config=None):
    """Merge a saved/older portfolio config with the current mandate defaults.

    The Streamlit app keeps settings in session state across code reloads, and
    exported settings can outlive a model revision.  Adding a new policy input
    must therefore be backward compatible at the boundary while validation
    remains strict after the merge.
    """
    defaults = load_config()
    if config is None:
        return defaults
    if not isinstance(config, dict):
        raise ValueError('Portfolio config must be a JSON object.')
    merged = deepcopy(defaults)
    merged.update(config)
    return merged


def validate_config(c):
    if c['tickers'] != ['BIL', 'IEF', 'LQD', 'VTI']:
        raise ValueError('Universe must be BIL, IEF, LQD, VTI; do not relabel other source data.')
    for key in ('return_premium', 'additional_annual_cost', 'return_buffer', 'volatility_limit', 'equity_weight_limit'):
        value = c[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or not 0 <= value <= 1:
            raise ValueError(key + ' must be a finite decimal rate between zero and one.')
    if not isinstance(c['equity_return_shift'], (int, float)) or not isfinite(c['equity_return_shift']):
        raise ValueError('Equity return shift must be finite.')
    if isinstance(c['window_months'], bool) or not isinstance(c['window_months'], int) or not 12 <= c['window_months'] <= 120:
        raise ValueError('Estimation window must be an integer from 12 to 120 months.')
    if c['scheduled_withdrawals'] is not False or c['horizon_years'] != 7:
        raise ValueError('This mandate uses seven years and no scheduled withdrawals.')
    p.validate_weights(c['benchmark_weights'], 4)


def grid():
    for a in range(21):
        for b in range(21 - a):
            for c in range(21 - a - b):
                yield [a/20, b/20, c/20, (20-a-b-c)/20]


def evaluate(weights, sleeves, covariance, config, target):
    row = p.evaluate(weights, sleeves, covariance, target + config['additional_annual_cost'])
    row['gross_return'] = row.pop('return')
    row.pop('reserve')
    row.pop('meets_objective')
    row['net_return'] = row['gross_return'] - config['additional_annual_cost']
    row['buffer_target'] = target + config['return_buffer']
    row['buffer_margin'] = row['net_return'] - row['buffer_target']
    row['buffer_verdict'] = 'PASS' if row['buffer_margin'] >= -1e-12 else 'FAIL — historical cushion below policy buffer'
    rules = {
        'Fully invested and long-only': abs(fsum(weights)-1) <= 1e-12 and min(weights) >= 0,
        'Net return proxy >= Treasury rate + premium': row['net_return'] + 1e-12 >= target,
        'Annual volatility <= limit': row['volatility'] <= config['volatility_limit'] + 1e-12,
        'U.S. equity weight <= configured cap': weights[3] <= config['equity_weight_limit'] + 1e-12,
    }
    row['rules'] = {name: 'PASS' if ok else 'FAIL' for name, ok in rules.items()}
    row['failed_rules'] = [name for name, ok in rules.items() if not ok]
    row['modeled_verdict'] = 'FAIL' if row['failed_rules'] else 'PASS'
    row['deployment_verdict'] = 'FAIL — validation and review incomplete'
    return row


def calculate(config=None):
    c = with_defaults(config)
    validate_config(c)
    prices, signal, source = read_market(c['decision_date'], c['window_months'])
    target = signal['rate'] + c['return_premium']
    estimate = p.estimate_from_csv(prices)
    if [s['name'] for s in estimate['sleeves']] != c['tickers']:
        raise ValueError('Price order does not match the mandate.')
    estimate['sleeves'][3]['return'] += c['equity_return_shift']
    sleeves = estimate['sleeves']
    covariance = p.covariance_matrix(sleeves, estimate['correlations'])
    baselines = {'Equal weight': p.equal_weights(sleeves),
                 'Inverse volatility': p.inverse_volatility_weights(sleeves),
                 '60/40 benchmark': c['benchmark_weights']}
    rows = {name: evaluate(w, sleeves, covariance, c, target) for name, w in baselines.items()}
    best = None
    best_within_risk = None
    for weights in grid():
        row = evaluate(weights, sleeves, covariance, c, target)
        risk_ok = all(ok == 'PASS' for rule, ok in row['rules'].items() if not rule.startswith('Net return'))
        if risk_ok and (best_within_risk is None or row['net_return'] > best_within_risk['net_return']):
            best_within_risk = row
        if not row['failed_rules'] and (best is None or row['volatility'] < best['volatility'] - 1e-12):
            best = row
    rows['Constrained portfolio'] = best
    full_window = min(120, max(c['window_months'] * 2, c['window_months']))
    holdout_months = full_window - c['window_months']
    holdout = {'status': 'NOT AVAILABLE', 'selection_window_months': c['window_months'],
               'holdout_window_months': holdout_months, 'selected_weights': None,
               'net_return': None, 'volatility': None, 'first_return_month': None,
               'last_return_month': None, 'reason': 'The retained history does not contain a separate earlier window.'}
    if holdout_months >= 12:
        full_prices, _, _ = read_market(c['decision_date'], full_window)
        holdout_rows = list(csv.reader(StringIO(full_prices.getvalue())))
        holdout_text = StringIO()
        csv.writer(holdout_text).writerows(holdout_rows[:holdout_months + 2])
        holdout_estimate = p.estimate_from_csv(StringIO(holdout_text.getvalue()))
        holdout_sleeves = holdout_estimate['sleeves']
        holdout_covariance = p.covariance_matrix(holdout_sleeves, holdout_estimate['correlations'])
        holdout_row = None if best is None else evaluate(best['weights'], holdout_sleeves, holdout_covariance, c, target)
        if holdout_row is not None:
            holdout = {'status': 'PASS' if holdout_row['net_return'] + 1e-12 >= target and holdout_row['volatility'] <= c['volatility_limit'] + 1e-12 else 'FAIL',
                       'selection_window_months': c['window_months'], 'holdout_window_months': holdout_months,
                       'selected_weights': list(best['weights']), 'net_return': holdout_row['net_return'],
                       'volatility': holdout_row['volatility'], 'first_return_month': holdout_estimate['first_return_month'],
                       'last_return_month': holdout_estimate['last_return_month'],
                       'meets_target': holdout_row['net_return'] + 1e-12 >= target,
                       'meets_volatility_limit': holdout_row['volatility'] <= c['volatility_limit'] + 1e-12,
                       'reason': 'The current lowest-risk grid weights were evaluated on the earlier retained monthly-return window.'}
    buffer_status = 'NOT AVAILABLE' if best is None else best['buffer_verdict']
    deployment_gaps = list(DEPLOYMENT_GAPS)
    if buffer_status != 'PASS':
        deployment_gaps.append('Historical return cushion does not meet the sized durability buffer.')
    if holdout['status'] != 'PASS':
        deployment_gaps.append('The selected weights do not yet pass the earlier-period holdout check.')
    return {'config': c, 'price_source': source, 'signal': signal, 'net_return_target': target,
            'buffer_target': target + c['return_buffer'], 'buffer_status': buffer_status,
            'holdout_validation': holdout,
            'estimate': estimate, 'portfolios': rows, 'best_within_risk': best_within_risk,
            'status': 'FEASIBLE' if best else 'STOP — no feasible 5-point allocation',
            'decision': DECISION if best else REJECT, 'deployment_gaps': deployment_gaps}


def stress_suite(config=None):
    base = load_config() if config is None else config
    changes = {
        'Base': {},
        'Estimate: VTI minus 1 percentage point': {'equity_return_shift': base['equity_return_shift'] - .01},
        'Window: 36 months' if base['window_months'] != 36 else 'Window: 60 months': {'window_months': 36 if base['window_months'] != 36 else 60},
        'Cost: plus 1 percentage point': {'additional_annual_cost': min(1., base['additional_annual_cost'] + .01)},
        'Constraint: U.S. equity cap at most 25%': {'equity_weight_limit': min(base['equity_weight_limit'], .25)},
        'Target: premium plus 1 percentage point': {'return_premium': min(1., base['return_premium'] + .01)},
    }
    return {name: calculate(dict(base, **change)) for name, change in changes.items()}


def table_rows(result):
    records = []
    for name, row in result['portfolios'].items():
        if row is None:
            records.append({'Portfolio': name, 'Weights BIL / IEF / LQD / VTI': 'No feasible allocation',
                            'Gross': '—', 'Net proxy': '—', 'Volatility': '—',
                            'Modeled verdict': 'FAIL: infeasible', 'Deployment': 'FAIL'})
        else:
            records.append({'Portfolio': name, 'Weights BIL / IEF / LQD / VTI': ' / '.join(f'{w:.2%}' for w in row['weights']),
                            'Gross': f"{row['gross_return']:.2%}", 'Net proxy': f"{row['net_return']:.2%}",
                            'Volatility': f"{row['volatility']:.2%}",
                            'Modeled verdict': row['modeled_verdict'] + (': ' + '; '.join(row['failed_rules']) if row['failed_rules'] else ''),
                            'Deployment': row['deployment_verdict']})
    return records


def markdown_table(rows):
    headings = list(rows[0])
    lines = ['| ' + ' | '.join(headings) + ' |', '| ' + ' | '.join(['---'] * len(headings)) + ' |']
    return '\n'.join(lines + ['| ' + ' | '.join(str(row[key]) for key in headings) + ' |' for row in rows])
