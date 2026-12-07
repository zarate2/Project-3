"""Company-neutral owner-earnings valuation built from retained SEC facts.

This is intentionally separate from the ELV insurer/FCFE model. It gives other
watchlist companies the same decision workflow—drivers, scenarios, DCF,
sensitivity and a qualified investment screen—without importing ELV-specific
capital or operating assumptions.
"""
from __future__ import annotations

from math import isfinite


DEFAULTS={
    'growth_rate': .10,
    'discount_rate': .10,
    'terminal_growth': .025,
    'forecast_years': 5,
}


def _value(owner_earnings_m,growth,discount,terminal_growth,years):
    if owner_earnings_m is None or owner_earnings_m <= 0:
        return None
    if discount <= terminal_growth or discount <= -1 or terminal_growth <= -1:
        return None
    cashflows=[owner_earnings_m*((1+growth)**year) for year in range(1,years+1)]
    present=sum(cashflows[year-1]/((1+discount)**year) for year in range(1,years+1))
    terminal=cashflows[-1]*(1+terminal_growth)/(discount-terminal_growth)
    terminal_present=terminal/((1+discount)**years)
    return {'equity_value_m':present+terminal_present,'explicit_value_m':present,
            'terminal_value_m':terminal_present,'terminal_share':terminal_present/(present+terminal_present)}


def _per_share(value_m,shares):
    if value_m is None or shares is None or shares <= 0:
        return None
    return value_m*1_000_000/shares


def _cagr(first,last,periods):
    if first is None or last is None or first <= 0 or last <= 0 or periods <= 0:
        return None
    return (last/first)**(1/periods)-1


def build(packet, assumptions=None):
    settings={**DEFAULTS,**(assumptions or {})}
    rows=packet.get('rows',[])
    if not rows:
        raise ValueError('No annual facts are available for generic valuation.')
    latest=rows[-1]
    owner=latest.get('owner_earnings',{}).get('value')
    revenue=latest.get('revenue',{}).get('value')
    net_income=latest.get('net_income',{}).get('value')
    capex=latest.get('capital_spending',{}).get('value')
    equity=latest.get('equity',{}).get('value')
    shares=packet.get('shares_outstanding',{}).get('value')
    owner_m=None if owner is None else owner/1_000_000
    revenue_m=None if revenue is None else revenue/1_000_000
    net_income_m=None if net_income is None else net_income/1_000_000
    capex_m=None if capex is None else capex/1_000_000
    equity_m=None if equity is None else equity/1_000_000
    years=max(1,int(settings['forecast_years']))
    growth=float(settings['growth_rate']); discount=float(settings['discount_rate']); terminal=float(settings['terminal_growth'])
    scenarios={}
    for name,rate in [('Low',max(-.05,growth-.05)),('Base',growth),('High',min(.25,growth+.05))]:
        result=_value(owner_m,rate,discount,terminal,years)
        scenarios[name]={**(result or {}),'growth_rate':rate,
                         'per_share':_per_share(None if result is None else result['equity_value_m'],shares)}
    historical_owner=_cagr(rows[0].get('owner_earnings',{}).get('value'),owner,len(rows)-1)
    historical_revenue=_cagr(rows[0].get('revenue',{}).get('value'),revenue,len(rows)-1)
    sensitivity=[]
    for g in [growth-.02,growth,growth+.02]:
        row={'growth_rate':g}
        for d in [discount-.01,discount,discount+.01]:
            value=_value(owner_m,g,d,terminal,years)
            row[f'discount_{d:.4f}']=_per_share(None if value is None else value['equity_value_m'],shares)
        sensitivity.append(row)
    return {
        'ticker':packet.get('ticker'),'company':packet.get('company'),'fiscal_year_end':latest.get('fiscal_year_end'),
        'latest':{'revenue_m':revenue_m,'net_income_m':net_income_m,'owner_earnings_m':owner_m,
                  'capital_spending_m':capex_m,'equity_m':equity_m,'shares':shares},
        'historical_cagr':{'owner_earnings':historical_owner,'revenue':historical_revenue},
        'assumptions':{'growth_rate':growth,'discount_rate':discount,'terminal_growth':terminal,'forecast_years':years},
        'scenarios':scenarios,'sensitivity':sensitivity,
        'limitations':['Owner earnings is operating cash flow minus reported capital spending, not verified FCFE.',
                       'Growth, discount rate and terminal growth are analyst inputs, not forecasts supplied by SEC.',
                       'Per-share values require the latest disclosed common-share count and do not include a live market price.',
                       'Industry-specific accounting, debt, dilution, taxes, liquidity and competitive risk require separate review.']}


def decision(valuation, reference_price=None, quality_checks=None):
    base=valuation.get('scenarios',{}).get('Base',{}).get('per_share')
    if base is None:
        return {'verdict':'DEFER — valuation unavailable','reference_price':reference_price,'base_value_per_share':None,'margin_of_safety':None,
                'action':'Obtain complete owner-earnings and share-count evidence before making an investment decision.'}
    if reference_price is None or reference_price <= 0:
        return {'verdict':'DEFER — reference price required','reference_price':reference_price,'base_value_per_share':base,'margin_of_safety':None,
                'action':'Enter a dated reference price; the SEC facts alone cannot determine whether the stock is attractively priced.'}
    margin=base/reference_price-1
    if quality_checks and any(value != 'pass' for value in quality_checks.values()):
        verdict='WATCH — quality screen needs investigation'
    elif margin >= .15:
        verdict='RESEARCH CANDIDATE — base case shows a valuation cushion'
    elif margin >= 0:
        verdict='WATCH — base case has limited valuation cushion'
    else:
        verdict='DEFER — base case is below the reference price'
    return {'verdict':verdict,'reference_price':reference_price,'base_value_per_share':base,'margin_of_safety':margin,
            'action':'This is a research screen, not an automatic buy recommendation.'}
