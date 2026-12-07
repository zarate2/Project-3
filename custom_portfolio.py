"""User-selected stocks/ETFs using the reused Project 2 portfolio mathematics."""
import csv
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from io import StringIO
import json
from math import isfinite
from pathlib import Path
from urllib import request, parse, error
from zoneinfo import ZoneInfo
from company_facts import validate_ticker
from investment import portfolio as engine

ROOT=Path(__file__).resolve().parent


def fetch_reference_price(ticker, reference_date):
    """Fetch an adjusted close on or before a selected historical date."""
    ticker=validate_ticker(ticker)
    if not isinstance(reference_date,date):
        raise ValueError('Reference date must be a calendar date.')
    if reference_date>=date.today():
        raise ValueError('Choose a completed historical date before today.')
    start=reference_date-timedelta(days=10)
    end=reference_date+timedelta(days=2)
    period1=int(datetime.combine(start,datetime.min.time(),tzinfo=timezone.utc).timestamp())
    period2=int(datetime.combine(end,datetime.min.time(),tzinfo=timezone.utc).timestamp())
    url=('https://query1.finance.yahoo.com/v8/finance/chart/'+parse.quote(ticker.replace('.','-'))+
         f'?period1={period1}&period2={period2}&interval=1d&events=history&includeAdjustedClose=true')
    try:
        req=request.Request(url,headers={'User-Agent':'Mozilla/5.0 CapstoneEducationalResearch'})
        with request.urlopen(req,timeout=20) as response:raw=response.read(5_000_001)
        if len(raw)>5_000_000:raise ValueError('Price response exceeds size limit.')
        payload=json.loads(raw)
    except (error.URLError,TimeoutError,json.JSONDecodeError):
        raise ValueError('Historical price download failed for '+ticker+'. Use a sourced price input instead.') from None
    try:
        series=payload['chart']['result'][0]
        meta=series['meta']
        if meta['symbol'].replace('-','.').upper()!=ticker.replace('-','.').upper() or meta['currency']!='USD':
            raise ValueError('Unexpected ticker or non-USD price history.')
        stamps=series['timestamp']; prices=series['indicators']['adjclose'][0]['adjclose']
        if len(stamps)!=len(prices):raise ValueError('Historical price series length mismatch.')
        candidates=[]
        for stamp,value in zip(stamps,prices):
            used_date=datetime.fromtimestamp(stamp,ZoneInfo(meta['exchangeTimezoneName'])).date()
            if used_date<=reference_date and value is not None and isfinite(value) and value>0:
                candidates.append((used_date,float(value)))
        if not candidates:raise ValueError('No completed trading day was available on or before '+reference_date.isoformat()+'.')
        used_date,price=max(candidates,key=lambda item:item[0])
    except (KeyError,TypeError,IndexError) as exc:
        raise ValueError('Price provider returned an incomplete response.') from exc
    digest=sha256(raw).hexdigest()
    path=ROOT/'local/prices'/f'reference-{ticker}-{digest[:12]}.json'
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    return {'ticker':ticker,'requested_date':reference_date.isoformat(),'used_date':used_date.isoformat(),
            'price':price,'adjusted_close':True,
            'source':{'url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat(),
                      'sha256':digest,'raw_file':str(path.relative_to(ROOT))}}


def selected_csv(text,tickers):
    tickers=[validate_ticker(t) for t in tickers]
    if not 1<=len(tickers)<=6 or len(set(tickers))!=len(tickers):
        raise ValueError('Choose one to six unique tickers.')
    rows=list(csv.reader(StringIO(text.lstrip('\ufeff'))))
    if not rows or not rows[0] or rows[0][0].strip().lower()!='date':
        raise ValueError('CSV must start with Date and ticker headers.')
    headers=[x.strip().upper() for x in rows[0]]
    if len(set(headers))!=len(headers) or any(t not in headers for t in tickers):
        raise ValueError('Every selected ticker needs a unique price column.')
    if any(len(row)!=len(headers) for row in rows[1:]):
        raise ValueError('CSV rows must have the same number of columns.')
    out=StringIO();writer=csv.writer(out);writer.writerow(['Date',*tickers])
    for row in rows[1:]:
        writer.writerow([row[0],*[row[headers.index(t)] for t in tickers]])
    return out.getvalue()


def month_prices(payload,ticker,today=None):
    today=today or date.today()
    try:
        series=payload['chart']['result'][0]
        meta=series['meta']
        if meta['symbol'].replace('-','.').upper()!=ticker.replace('-','.').upper() or meta['currency']!='USD':
            raise ValueError('Unexpected ticker or non-USD price history.')
        prices=series['indicators']['adjclose'][0]['adjclose']; stamps=series['timestamp']
        if len(prices)!=len(stamps):raise ValueError('Price history length mismatch.')
        result={}
        for stamp,value in zip(stamps,prices):
            month=datetime.fromtimestamp(stamp,ZoneInfo(meta['exchangeTimezoneName'])).strftime('%Y-%m-01')
            if month[:7]>=today.isoformat()[:7]:continue
            if value is None or not isfinite(value) or value<=0:raise ValueError('Missing/nonpositive adjusted close.')
            if month in result:raise ValueError('Duplicate monthly observations.')
            result[month]=value
        return result
    except (KeyError,TypeError,IndexError) as exc:
        raise ValueError('Price provider returned an incomplete response.') from exc


def fetch_prices(tickers,months=60):
    tickers=[validate_ticker(t) for t in tickers]
    if not 1<=len(tickers)<=6 or len(set(tickers))!=len(tickers):raise ValueError('Select one to six unique tickers.')
    histories={};sources=[]
    for ticker in tickers:
        url='https://query1.finance.yahoo.com/v8/finance/chart/'+parse.quote(ticker.replace('.','-'))+'?range=10y&interval=1mo&events=history&includeAdjustedClose=true'
        try:
            req=request.Request(url,headers={'User-Agent':'Mozilla/5.0 CapstoneEducationalResearch'})
            with request.urlopen(req,timeout=20) as response:raw=response.read(5_000_001)
            if len(raw)>5_000_000:raise ValueError('Price response exceeds size limit.')
            payload=json.loads(raw)
        except (error.URLError,TimeoutError,json.JSONDecodeError):
            raise ValueError('Price download failed for '+ticker+'. Use a sourced adjusted-price CSV instead.') from None
        histories[ticker]=month_prices(payload,ticker)
        digest=sha256(raw).hexdigest()
        path=ROOT/'local/prices'/f'{ticker}-{digest[:12]}.json';path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        sources.append({'ticker':ticker,'url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat(),
                        'sha256':digest,'raw_file':str(path.relative_to(ROOT))})
    common=set.intersection(*(set(h) for h in histories.values()))
    dates=sorted(common)[-(months+1):]
    if len(dates)<months+1:raise ValueError('Insufficient shared complete months; use a shorter window or more history.')
    out=StringIO();writer=csv.writer(out);writer.writerow(['Date',*tickers])
    for month in dates:writer.writerow([month,*[histories[t][month] for t in tickers]])
    # Reject interior missing months; do not silently use nonmonthly returns.
    engine.estimate_from_csv(StringIO(out.getvalue()))
    return out.getvalue(),sources


def allocations(n,remaining=10,prefix=()):
    if n==1:
        yield [*prefix,remaining/10]
    else:
        for amount in range(remaining+1):
            yield from allocations(n-1,remaining-amount,(*prefix,amount/10))


def evaluate_csv(text,tickers,weights,window=60,target=.08,risk_limit=.12,cost=.0025,max_weight=1.,sources=None):
    for name,value in [('target',target),('risk_limit',risk_limit),('cost',cost),('max_weight',max_weight)]:
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not isfinite(value) or not 0<=value<=1:
            raise ValueError(name+' must be a decimal fraction between zero and one.')
    if isinstance(window,bool) or not isinstance(window,int) or not 12<=window<=120:raise ValueError('Use 12–120 monthly returns.')
    text=selected_csv(text,tickers)
    engine.estimate_from_csv(StringIO(text))  # Validate the full provided calendar.
    rows=list(csv.reader(StringIO(text)))
    if len(rows)<window+2:raise ValueError('Not enough complete monthly prices for this estimation window.')
    if rows[-1][0][:7]>=date.today().isoformat()[:7]:raise ValueError('Exclude the current incomplete month and future months.')
    out=StringIO();writer=csv.writer(out);writer.writerow(rows[0]);writer.writerows(rows[-(window+1):])
    estimate=engine.estimate_from_csv(StringIO(out.getvalue()))
    sleeves=estimate['sleeves'];cov=engine.covariance_matrix(sleeves,estimate['correlations'])
    engine.validate_weights(weights,len(tickers))
    def evaluate(w):
        gross=engine.expected_return(w,sleeves);vol=engine.portfolio_volatility(w,cov)
        reasons=[]
        if gross-cost<target-1e-12:reasons.append('Net estimate below target')
        if vol>risk_limit+1e-12:reasons.append('Volatility above limit')
        if max(w)>max_weight+1e-12:reasons.append('Position exceeds concentration cap')
        return {'weights':w,'gross_return':gross,'net_return':gross-cost,'volatility':vol,'failed_rules':reasons,'feasible':not reasons}
    comparisons={'Your weights':evaluate(weights),'Equal weight':evaluate(engine.equal_weights(sleeves)),
                 'Inverse volatility':evaluate(engine.inverse_volatility_weights(sleeves))}
    feasible=[evaluate(w) for w in allocations(len(tickers)) if max(w)<=max_weight+1e-12]
    feasible=[r for r in feasible if r['feasible']]
    comparisons['Lowest risk on 10-point grid']=min(feasible,key=lambda r:r['volatility']) if feasible else None
    return {'tickers':tickers,'estimate':estimate,'comparisons':comparisons,
            'policy':{'target':target,'risk_limit':risk_limit,'cost':cost,'max_weight':max_weight,'window':window},
            'sources':sources or [],'price_csv_sha256':sha256(text.encode()).hexdigest(),'selected_price_csv':out.getvalue(),
            'decision':'PAPER RESEARCH ONLY — review valuation and independent risk/implementation evidence before investment.' if comparisons['Your weights']['feasible'] else 'REVISE your weights or defer — selected portfolio fails the stated research rules.',
            'limitations':'Historical arithmetic estimates, not a strategy backtest or maximum loss. Prices from one retrieval may contain later adjustments. No trades, turnover, tax or liquidity model.'}
