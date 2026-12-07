"""Local watchlist, independent of session-only financial controls."""
from datetime import datetime, timezone
import json
from pathlib import Path
from company_facts import validate_ticker

DEFAULT_PATH = Path(__file__).resolve().parent/'local/watchlist.json'


def load(path=DEFAULT_PATH):
    path=Path(path)
    if not path.exists():
        return []
    values=json.loads(path.read_text())
    if not isinstance(values,list) or any(not isinstance(v,dict) for v in values):
        raise ValueError('Invalid watchlist file; restore a saved export.')
    for row in values:
        validate_ticker(row['ticker'])
    return values


def save(ticker, note='', decision='Not analyzed', path=DEFAULT_PATH):
    ticker=validate_ticker(ticker);path=Path(path)
    rows=load(path)
    row={'ticker':ticker,'note':str(note)[:2000],'screen_decision':str(decision),
         'saved_utc':datetime.now(timezone.utc).isoformat()}
    rows=[r for r in rows if r['ticker']!=ticker]+[row]
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(rows,indent=2)+'\n');temp.replace(path)
    return rows


def remove(ticker,path=DEFAULT_PATH):
    path=Path(path);ticker=validate_ticker(ticker)
    rows=[r for r in load(path) if r['ticker']!=ticker]
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(rows,indent=2)+'\n');temp.replace(path)


def screen(packet):
    """A business-quality screen, explicitly not a buy decision or fair value."""
    results=list(packet['checks'].values())
    if any(v=='not known' for v in results):
        verdict='DEFER — incomplete comparable annual facts'
    elif any(v=='fail' for v in results):
        verdict='WATCH — business-quality checks need investigation'
    else:
        verdict='RESEARCH CANDIDATE — passes the retained business-quality screen'
    return {'verdict':verdict,'investment_action':'DEFER investment pending company-specific valuation and risk review',
            'checks':packet['checks'],
            'limitations':['CFO minus capital spending is a proxy, not verified owner earnings or FCFE.',
                           'ROE uses year-end equity; accounting definitions and industry suitability need review.',
                           'A strong business can be overpriced; this screen has no price/value comparison.',
                           'Latest-filed comparative annual facts are not a point-in-time backtest.']}
