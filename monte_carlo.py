"""Historical bootstrap Monte Carlo for a selected 10-point-grid portfolio.

This module deliberately simulates the selected portfolio's historical monthly
cross-asset returns together. Sampling complete return rows preserves the
observed co-movement between the selected assets without adding a numerical
package or pretending that the historical sample is a forecast.
"""
import csv
from datetime import date
from io import StringIO
from math import fsum, isfinite
import random


def _validate_decimal(name, value, low=0.0, high=1.0):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or not low <= value <= high:
        raise ValueError(f'{name} must be a finite decimal between {low} and {high}.')


def monthly_returns(text):
    """Parse consecutive monthly adjusted prices into aligned return rows."""
    rows = list(csv.reader(StringIO(text.lstrip('\ufeff'))))
    if not rows or len(rows[0]) < 2 or rows[0][0].strip().lower() != 'date':
        raise ValueError('Price CSV must start with Date and at least one ticker.')
    tickers = [cell.strip().upper() for cell in rows[0][1:]]
    if any(not ticker for ticker in tickers) or len(set(tickers)) != len(tickers):
        raise ValueError('Price CSV ticker headers must be unique and nonempty.')
    prices = []
    previous_month = None
    for line_number, row in enumerate(rows[1:], start=2):
        if len(row) != len(tickers) + 1:
            raise ValueError(f'Price CSV row {line_number} has missing or extra columns.')
        try:
            stamp = date.fromisoformat(row[0].strip())
            values = [float(cell) for cell in row[1:]]
        except ValueError as exc:
            raise ValueError(f'Price CSV row {line_number} must contain a date and numeric prices.') from exc
        month = stamp.year * 12 + stamp.month
        if previous_month is not None and month != previous_month + 1:
            raise ValueError('Price CSV dates must be consecutive monthly observations.')
        if any(not isfinite(value) or value <= 0 for value in values):
            raise ValueError(f'Price CSV row {line_number} contains a nonpositive or nonfinite price.')
        previous_month = month
        prices.append(values)
    if len(prices) < 3:
        raise ValueError('Monte Carlo needs at least two monthly return observations.')
    returns = [[new / old - 1 for new, old in zip(prices[index], prices[index - 1])]
               for index in range(1, len(prices))]
    return tickers, returns


def _percentile(values, probability):
    ordered = sorted(values)
    if not ordered:
        raise ValueError('Cannot calculate a percentile from no simulation results.')
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def simulate(text, weights, simulations=5000, horizon_years=7, annual_cost=0.0025,
             target=0.08, seed=42):
    """Bootstrap monthly returns and return terminal portfolio statistics.

    The weights are expected to be the exact result selected by the custom
    portfolio engine, normally ``Lowest risk on 10-point grid``. Costs are
    applied monthly as an annual expense factor. The returned summary is
    deterministic for a fixed seed and input data.
    """
    tickers, returns = monthly_returns(text)
    if len(weights) != len(tickers):
        raise ValueError('Monte Carlo weights must match the price CSV tickers.')
    if any(isinstance(weight, bool) or not isinstance(weight, (int, float)) or not isfinite(weight) or weight < 0 for weight in weights):
        raise ValueError('Monte Carlo weights must be finite and nonnegative.')
    if abs(fsum(weights) - 1.0) > 1e-12:
        raise ValueError('Monte Carlo weights must sum to 100%.')
    if isinstance(simulations, bool) or not isinstance(simulations, int) or not 1 <= simulations <= 100_000:
        raise ValueError('Simulations must be an integer from 1 to 100,000.')
    if isinstance(horizon_years, bool) or not isinstance(horizon_years, int) or not 1 <= horizon_years <= 50:
        raise ValueError('Horizon must be an integer from 1 to 50 years.')
    _validate_decimal('Annual cost', annual_cost)
    _validate_decimal('Target return', target)
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError('Seed must be a nonnegative integer.')

    months = horizon_years * 12
    cost_factor = (1.0 - annual_cost) ** (1.0 / 12.0)
    rng = random.Random(seed)
    terminal_values = []
    for _ in range(simulations):
        value = 1.0
        for _ in range(months):
            sampled = returns[rng.randrange(len(returns))]
            monthly_return = fsum(weight * asset_return for weight, asset_return in zip(weights, sampled))
            value *= (1.0 + monthly_return) * cost_factor
        terminal_values.append(value)

    annualized_returns = [value ** (1.0 / horizon_years) - 1.0 if value > 0 else -1.0
                          for value in terminal_values]
    histogram_bins = 20
    histogram_low = min(annualized_returns)
    histogram_high = max(annualized_returns)
    histogram = []
    if histogram_high <= histogram_low:
        histogram = [{'Annualized return range': f'{histogram_low:.2%}',
                      'Simulations': simulations}]
    else:
        width = (histogram_high - histogram_low) / histogram_bins
        counts = [0] * histogram_bins
        for value in annualized_returns:
            index = min(histogram_bins - 1, int((value - histogram_low) / width))
            counts[index] += 1
        histogram = [{'Annualized return range': f'{histogram_low + index * width:.2%} to {histogram_low + (index + 1) * width:.2%}',
                      'Simulations': count}
                     for index, count in enumerate(counts)]
    terminal_summary = {f'p{level}': _percentile(terminal_values, level / 100)
                        for level in (5, 25, 50, 75, 95)}
    return_summary = {f'p{level}': _percentile(annualized_returns, level / 100)
                      for level in (5, 25, 50, 75, 95)}
    return {
        'method': 'Historical monthly bootstrap with replacement and fixed monthly weights',
        'tickers': tickers,
        'weights': list(weights),
        'simulations': simulations,
        'horizon_years': horizon_years,
        'monthly_observations': len(returns),
        'annual_cost': annual_cost,
        'target_return': target,
        'seed': seed,
        'terminal_value': terminal_summary,
        'annualized_return': return_summary,
        'mean_terminal_value': fsum(terminal_values) / simulations,
        'mean_annualized_return': fsum(annualized_returns) / simulations,
        'probability_of_loss': sum(value < 1.0 for value in terminal_values) / simulations,
        'probability_meet_target': sum(value >= target for value in annualized_returns) / simulations,
        'minimum_annualized_return': min(annualized_returns),
        'maximum_annualized_return': max(annualized_returns),
        'histogram': histogram,
    }


def distribution_rows(result):
    """Return the compact annualized-return histogram prepared by ``simulate``."""
    return list(result['histogram'])
