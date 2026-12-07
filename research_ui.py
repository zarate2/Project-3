"""Ticker → watchlist → portfolio workflow; numerical engines stay reusable."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import streamlit as st
import company_facts
import custom_portfolio
import watchlist

ROOT=Path(__file__).resolve().parent


def ticker_page():
    st.header('Research a ticker')
    st.write('ELV has the full Project 1 valuation workbench. Other SEC-reporting companies can enter a business-quality screen and watchlist; a passing screen does not establish that the stock is attractively priced.')
    ticker_text=st.text_input('Ticker',value='ELV')
    try:
        ticker=company_facts.validate_ticker(ticker_text)
    except ValueError as exc:
        st.error(str(exc));return
    packet=st.session_state.get('company_packet')
    if ticker=='ELV':
        st.info('ELV: WATCH / DEFER. The app uses the retained Project 1 valuation for ELV. Open Corporate analysis for the linked statements, DCF, low/base/high cases, sensitivities, reverse DCF, peers, source notes and validation checks. Integration & risk connects that valuation to position sizing.')
        decision='ELV — WATCH / DEFER; full corporate workbench available'
    else:
        st.caption('SEC annual 10-K facts: revenue, income, cash flow, capital spending, equity, liabilities and R&D. Missing tags remain unknown. Some financial institutions and foreign filers need different methods.')
        if 'sec_user_agent' not in st.session_state:
            st.session_state.sec_user_agent=os.environ.get('SEC_USER_AGENT','')
        sec_user_agent=st.text_input('SEC User-Agent',key='sec_user_agent',placeholder='Your Name your.email@example.com',help='Held only in this local app session. The SEC requires a name and real email for public data requests; do not use an API key here.')
        cols=st.columns(2)
        if cols[0].button('Fetch SEC annual facts'):
            try:
                with st.spinner('Fetching public SEC facts…'):
                    packet=company_facts.fetch_company(ticker,sec_user_agent,ROOT/'local/sec')
                st.session_state.company_packet=packet
            except ValueError as exc:
                st.error(str(exc))
                st.caption('No facts have been substituted. Confirm the ticker and enter a User-Agent such as “Your Name your.real.email@example.com”.')
            except (OSError,subprocess.SubprocessError) as exc:
                st.error('SEC download failed: '+str(exc))
                st.caption('Check the network connection and retry. No facts have been substituted.')
        if ticker=='NVDA' and cols[1].button('Use retained NVDA facts (Nov 19, 2026)'):
            meta=json.loads((ROOT/'sources/NVDA-manifest.json').read_text())
            raw=(ROOT/'sources/NVDA-companyfacts.json').read_bytes()
            if sha256(raw).hexdigest()!=meta[1]['sha256']:
                st.error('Retained source hash mismatch.');return
            packet=company_facts.analyze(json.loads(raw),'NVDA');packet['sources']=meta
            st.session_state.company_packet=packet
        decision='Not analyzed'
        if packet and packet['ticker']==ticker:
            result=watchlist.screen(packet);decision=result['verdict']
            st.subheader(packet['company']);st.info(decision);st.warning(result['investment_action'])
            st.dataframe(company_facts.table_rows(packet),hide_index=True,width='stretch')
            st.caption('Dollar amounts in USD millions; ROE and R&D/revenue in percent. Dates are fiscal period ends.')
            st.json(result)
            with st.expander('Tags, filing accessions, and source provenance'):
                st.json(packet)
            st.download_button('Save company evidence',json.dumps(packet,indent=2),ticker+'-facts.json','application/json')
            st.download_button('Save research report',company_facts.render_report(packet),ticker+'-research.md')
    note=st.text_area('Your watchlist note',placeholder='Why you want to follow this company; what would change your view.')
    if st.button('Save ticker to watchlist'):
        try:
            watchlist.save(ticker,note,decision)
            st.success(ticker+' saved. Open Watchlist & portfolio to assemble and test a basket.')
        except (ValueError,OSError) as exc:
            st.error(str(exc))


def portfolio_page():
    st.header('Watchlist → portfolio lab')
    try:
        saved=watchlist.load()
    except (ValueError,OSError,KeyError) as exc:
        st.error('Cannot read local watchlist: '+str(exc));return
    if saved:
        st.dataframe(saved,hide_index=True,width='stretch')
        st.download_button('Export watchlist',json.dumps(saved,indent=2),'watchlist.json','application/json')
    else:
        st.info('Your watchlist is empty. Save a company in Ticker research, or add a ticker below.')
    with st.form('add_watchlist'):
        ticker=st.text_input('Add a favorite ticker without analysis')
        if st.form_submit_button('Add favorite'):
            try:
                watchlist.save(ticker);st.rerun()
            except (ValueError,OSError) as exc:st.error(str(exc))
    if saved:
        remove=st.selectbox('Ticker to remove',[r['ticker'] for r in saved])
        if st.button('Remove selected favorite'):
            watchlist.remove(remove);st.rerun()
    options=list(dict.fromkeys([r['ticker'] for r in saved]+['BIL','IEF','LQD','VTI']))
    if st.button('Send favorites to portfolio'):
        if len(saved)>6:st.warning('Select up to six favorites for one portfolio test.')
        st.session_state.basket=[r['ticker'] for r in saved[:6]]
    if 'basket' not in st.session_state:st.session_state.basket=['BIL','IEF','LQD','VTI']
    st.session_state.basket=[t for t in st.session_state.basket if t in options]
    selected=st.multiselect('Portfolio tickers (up to six)',options,key='basket',max_selections=6)
    if not selected:return
    retained_tickers={'BIL','IEF','LQD','VTI'}
    price_sources=['Retained ETF data','Download selected stocks / ETFs','Upload adjusted-price CSV']
    st.caption('The retained sample covers four ETFs. Any combination of saved equities and ETFs can be tested with a downloaded or uploaded adjusted-price history.')
    mode_key='portfolio_price_source'
    if set(selected)-retained_tickers and st.session_state.get(mode_key)=='Retained ETF data':
        st.session_state[mode_key]='Download selected stocks / ETFs'
    default_mode=0 if set(selected)<=retained_tickers else 1
    mode=st.radio('Price source',price_sources,index=default_mode,key=mode_key)
    text=None;sources=[]
    if mode=='Retained ETF data':
        try:
            # Reuse source-integrity gates before accepting the retained example.
            from investment.market_data import read_market
            read_market('2026-11-23',60)
            text=custom_portfolio.selected_csv((ROOT/'investment/sources/market/prices.csv').read_text(),selected)
            sources=[json.loads((ROOT/'investment/sources/market/manifest.json').read_text())]
        except ValueError:
            st.info('This retained sample covers BIL, IEF, LQD and VTI only. Download or upload data for other tickers.')
    elif mode=='Download selected stocks / ETFs':
        if st.button('Download complete monthly adjusted prices'):
            try:
                with st.spinner('Downloading and checking price histories…'):
                    downloaded,meta=custom_portfolio.fetch_prices(selected,60)
                st.session_state.downloaded_prices={'tickers':selected.copy(),'text':downloaded,'sources':meta}
            except (ValueError,OSError) as exc:st.error(str(exc))
        cached=st.session_state.get('downloaded_prices')
        if cached and cached['tickers']==selected:text=cached['text'];sources=cached['sources']
    else:
        st.caption('CSV format: Date,AAPL,MSFT,… with consecutive completed monthly USD adjusted closes. No missing months or silent price filling.')
        uploaded=st.file_uploader('Adjusted-price CSV',type=['csv'])
        source_note=st.text_input('Provider, retrieval date, currency and adjusted-price definition')
        if uploaded and source_note.strip():
            try:
                text=uploaded.getvalue().decode('utf-8-sig')
                sources=[{'type':'User-provided; not independently verified','description':source_note,'sha256':sha256(uploaded.getvalue()).hexdigest()}]
            except UnicodeDecodeError:st.error('Upload a UTF-8 CSV.')
    if text is None:
        st.warning('Price data is required before the portfolio can be tested. Click Download complete monthly adjusted prices, or upload a sourced adjusted-price CSV.')
        return
    with st.form('custom_portfolio'):
        cols=st.columns(min(3,len(selected)));weights=[]
        for i,ticker in enumerate(selected):
            weights.append(cols[i%len(cols)].number_input(ticker+' weight (%)',0.,100.,100./len(selected),1.,key='weight_'+ticker)/100)
        a,b,c=st.columns(3)
        target=a.number_input('Net return target (%)',0.,100.,8.,.5)/100
        risk=b.number_input('Annual volatility limit (%)',0.,100.,12.,1.)/100
        cost=c.number_input('Additional annual cost (%)',0.,100.,.25,.25)/100
        cap=a.number_input('Maximum single position (%)',0.,100.,100.,5.)/100
        window=b.selectbox('Monthly returns to estimate',[12,36,60],index=2)
        submitted=st.form_submit_button('Test portfolio')
    current_signature=sha256(json.dumps({'tickers':selected,'text':text,'weights':weights,'window':window,'target':target,'risk':risk,'cost':cost,'cap':cap},sort_keys=True).encode()).hexdigest()
    if submitted:
        try:
            result=custom_portfolio.evaluate_csv(text,selected,weights,window,target,risk,cost,cap,sources)
            st.session_state.custom_result={'signature':current_signature,'result':result}
        except ValueError as exc:
            st.session_state.pop('custom_result',None);st.error(str(exc))
    cached=st.session_state.get('custom_result')
    if cached and cached['signature']==current_signature:
        result=cached['result'];st.info(result['decision'])
        st.dataframe([{'Portfolio':name,
                       'Weights':'—' if r is None else ' · '.join(f'{ticker} {weight:.1%}' for ticker,weight in zip(result['tickers'],r['weights'])),
                       'Net estimate':'—' if r is None else f"{r['net_return']:.2%}",
                       'Volatility':'—' if r is None else f"{r['volatility']:.2%}",
                       'Result':'No feasible grid portfolio' if r is None else 'PASS' if r['feasible'] else '; '.join(r['failed_rules'])}
                      for name,r in result['comparisons'].items()],hide_index=True,width='stretch')
        st.caption(result['limitations'])
        st.write('Estimate window: '+result['estimate']['first_return_month']+' through '+result['estimate']['last_return_month'])
        st.download_button('Save portfolio test',json.dumps(result,indent=2),'portfolio-test.json','application/json')
        st.download_button('Save exact prices used',result['selected_price_csv'],'portfolio-prices.csv','text/csv')
        if st.button('Save portfolio locally'):
            dest=ROOT/'local/portfolios';dest.mkdir(parents=True,exist_ok=True)
            path=dest/('portfolio-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')+'.json')
            path.write_text(json.dumps(result,indent=2)+'\n');st.success('Portfolio saved locally; use the download above for a portable copy.')
    elif cached:
        st.info('Inputs changed. Test again to update the result.')
    st.caption('Saved favorites and portfolio tests remain on this computer in local/. They are excluded from Git by default.')
