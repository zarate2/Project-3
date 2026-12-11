"""Start with python3 -m streamlit run app.py."""
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
import streamlit as st
from corporate import model as corporate
from investment import model as investment
import ai_review
import company_facts
import custom_portfolio
import generic_valuation
import integration
import monte_carlo
import research_ui
import watchlist
from run import render

st.set_page_config(page_title='Capstone | Company to portfolio', page_icon='📊', layout='wide')
st.title('Company to portfolio')
st.caption('Company research · U.S. ETF portfolio construction · integrated committee review')
st.caption('AI: OpenAI GPT-6 through Codex assisted development and drafting. Purdue GenAI review runs only when requested. '
           'I own the analysis and decision. For education, not investment advice.')

for key, default in [('corporate_inputs', corporate.BASE), ('portfolio_config', investment.load_config()), ('policy', integration.POLICY)]:
    if key not in st.session_state:
        st.session_state[key] = deepcopy(default)
    elif key == 'portfolio_config':
        # Streamlit sessions survive source reloads.  Merge the current
        # mandate defaults so a session created before a newly added setting
        # (such as return_buffer) does not stop every workspace.
        st.session_state[key] = investment.with_defaults(st.session_state[key])

with st.sidebar:
    page = st.radio('Workspace', ['Committee overview', 'Ticker research', 'Corporate analysis', 'Portfolio construction', 'Watchlist & portfolio', 'Monte Carlo simulation', 'Integration & risk', 'AI evidence review', 'Reports & validation'])
    st.caption('Version '+integration.VERSION+' · retained historical data · no trades')
    if st.button('Reset all financial assumptions'):
        for key in list(st.session_state):
            del st.session_state[key]
        st.rerun()
    st.info('For the locked experiment, close AI and commit your own prediction to GitHub before entering the chosen change. Use run.py for a network-free run.')

if page == 'Ticker research':
    research_ui.ticker_page()
    st.stop()
if page == 'Watchlist & portfolio':
    research_ui.portfolio_page()
    st.stop()


def retained_company_packet(ticker):
    """Load a fetched annual-facts packet from this session or local SEC cache."""
    packet=st.session_state.get('company_packet')
    # A previous app session can leave a packet from an older schema in memory.
    # Reuse it only when it contains the analyzed annual rows this page expects.
    rows=packet.get('rows') if isinstance(packet,dict) else None
    valid_rows=(isinstance(rows,list) and bool(rows) and isinstance(rows[-1],dict)
                and 'fiscal_year_end' in rows[-1])
    if packet and packet.get('ticker')==ticker and valid_rows:
        return packet
    facts_path=Path(__file__).resolve().parent/'local'/'sec'/f'{ticker}-companyfacts.json'
    manifest_path=Path(__file__).resolve().parent/'local'/'sec'/f'{ticker}-manifest.json'
    if not facts_path.exists():
        return None
    facts=json.loads(facts_path.read_text())
    packet=company_facts.analyze(facts,ticker)
    if manifest_path.exists():
        packet['sources']=json.loads(manifest_path.read_text())
    st.session_state['company_packet']=packet
    return packet


def show_committee_cards(dcf_per_share, portfolio, scenario_loss=None, max_weight=None, capital_authorized=0):
    """Render the six stable committee-summary facts for every company choice."""
    mix=portfolio['portfolios'].get('Constrained portfolio')
    first=st.columns(3)
    first[0].metric('Selected DCF / share','NOT AVAILABLE' if dcf_per_share is None else f"${dcf_per_share:.2f}")
    first[1].metric('Core net return estimate','INFEASIBLE' if mix is None else f"{mix['net_return']:.2%}")
    first[2].metric('Core volatility estimate','INFEASIBLE' if mix is None else f"{mix['volatility']:.2%}")
    second=st.columns(3)
    second[0].metric('Scenario loss','NOT SET' if scenario_loss is None else f"{scenario_loss:.2%}")
    second[1].metric('Diagnostic max position weight','NOT SET' if max_weight is None else f"{max_weight:.2%}")
    second[2].metric('Capital authorized',f"{capital_authorized:.0%}")


def show_watchlist_committee(ticker, row, packet, page_label='Committee overview'):
    """Show a non-ELV watchlist screen without applying ELV valuation assumptions."""
    st.header(f'{page_label} — {ticker}')
    if page_label == 'Committee overview':
        st.caption('This watchlist company uses the SEC annual-facts business-quality screen. ELV-specific valuation, insurer assumptions and the ELV position-limit bridge are not applied.')
    else:
        st.caption('This watchlist company uses the same research workflow—annual statements, owner-earnings DCF, sensitivity, quality checks and provenance—without importing ELV-specific insurer assumptions.')
    if row and row.get('note'):
        st.write('**Watchlist note:** '+row['note'])
    try:
        portfolio=investment.calculate(st.session_state.portfolio_config)
    except (ValueError,OSError,KeyError) as exc:
        st.error('ETF core could not be calculated: '+str(exc));return
    if not packet:
        show_committee_cards(None,portfolio)
        st.warning('No fetched SEC annual-facts packet is available for this ticker.')
        st.info('Open Ticker research, enter this ticker, provide the SEC User-Agent, and click Fetch SEC annual facts. The committee view will load the retained packet afterward.')
        return
    result=watchlist.screen(packet)
    annual_latest=packet['rows'][-1]
    st.subheader('Generic company valuation')
    st.caption('This workbench uses the company’s own owner-earnings proxy and share count. It provides the same decision categories as the ELV workbench—drivers, scenarios, DCF, sensitivity and an investment screen—without importing ELV insurer assumptions.')
    defaults=generic_valuation.DEFAULTS
    with st.form('generic_valuation_form_'+ticker):
        cols=st.columns(3)
        growth=cols[0].number_input('Forecast growth (%)',-20.,50.,defaults['growth_rate']*100,.5,key='generic_growth_'+ticker)/100
        discount=cols[1].number_input('Discount rate (%)',1.,50.,defaults['discount_rate']*100,.5,key='generic_discount_'+ticker)/100
        terminal=cols[2].number_input('Terminal growth (%)',-5.,20.,defaults['terminal_growth']*100,.25,key='generic_terminal_'+ticker)/100
        years=cols[0].selectbox('Forecast years',[3,5,7,10],index=1,key='generic_years_'+ticker)
        reference=cols[1].number_input('Dated reference price ($, optional)',0.,1_000_000.,0.,1.,key='generic_price_'+ticker)
        submitted=st.form_submit_button('Calculate generic valuation')
    settings={'growth_rate':growth,'discount_rate':discount,'terminal_growth':terminal,'forecast_years':years}
    try:
        valuation=generic_valuation.build(packet,settings)
    except ValueError as exc:
        st.error(str(exc));return
    latest=valuation['latest']
    cols=st.columns(3)
    cols[0].metric('Owner earnings proxy', 'not found' if latest['owner_earnings_m'] is None else f"${latest['owner_earnings_m']:,.1f}m")
    cols[1].metric('Shares disclosed', 'not found' if latest['shares'] is None else f"{latest['shares']/1_000_000:,.1f}m")
    cols[2].metric('Historical owner-earnings CAGR', 'not known' if valuation['historical_cagr']['owner_earnings'] is None else f"{valuation['historical_cagr']['owner_earnings']:.1%}")
    scenario_rows=[]
    for name,scenario in valuation['scenarios'].items():
        scenario_rows.append({'Scenario':name,'Growth':f"{scenario['growth_rate']:.1%}",
                              'Equity value ($m)':None if scenario.get('equity_value_m') is None else scenario['equity_value_m'],
                              'Value / share':None if scenario.get('per_share') is None else scenario['per_share'],
                              'Terminal share':None if scenario.get('terminal_share') is None else scenario['terminal_share']})
    st.dataframe(scenario_rows,hide_index=True,width='stretch')
    st.write('**DCF sensitivity — value per share**')
    st.dataframe([{'Growth':f"{row['growth_rate']:.1%}",**{key.replace('discount_','r = '):value for key,value in row.items() if key.startswith('discount_')}} for row in valuation['sensitivity']],hide_index=True,width='stretch')
    quality=watchlist.screen(packet)
    generic_decision=generic_valuation.decision(valuation,None if reference<=0 else reference,quality['checks'])
    low_per_share=valuation['scenarios'].get('Low',{}).get('per_share')
    scenario_loss=None
    max_weight=None
    if reference>0 and low_per_share is not None:
        scenario_loss=min(1.,max(0.,1.-low_per_share/reference))
        max_weight=min(integration.POLICY['position_cap'],integration.POLICY['loss_budget']/scenario_loss) if scenario_loss else integration.POLICY['position_cap']
    show_committee_cards(valuation['scenarios'].get('Base',{}).get('per_share'),portfolio,scenario_loss,max_weight,0)
    st.info(generic_decision['verdict'])
    st.warning(generic_decision['action'])
    if generic_decision['margin_of_safety'] is not None:
        st.metric('Base-case margin vs reference',f"{generic_decision['margin_of_safety']:.1%}")
    with st.expander('Generic valuation limits and inputs'):
        st.json({'inputs':valuation['assumptions'],'historical_cagr':valuation['historical_cagr'],'limitations':valuation['limitations']})
    cols=st.columns(3)
    cols[0].metric('Latest fiscal year',annual_latest.get('fiscal_year_end','not available'))
    revenue=annual_latest.get('revenue') or {}
    owner_earnings=annual_latest.get('owner_earnings') or {}
    cols[1].metric('Revenue',company_facts.display_value('revenue',revenue.get('value')) if revenue else 'not found')
    cols[2].metric('Owner earnings',company_facts.display_value('owner_earnings',owner_earnings.get('value')) if owner_earnings else 'not found')
    st.info(result['verdict'])
    st.warning(result['investment_action'])
    st.subheader('Annual-facts screen')
    st.dataframe(company_facts.table_rows(packet),hide_index=True,width='stretch')
    st.write('**Checks**')
    st.dataframe([{'Check':k,'Result':v} for k,v in result['checks'].items()],hide_index=True,width='stretch')
    with st.expander('Screen limitations and source provenance'):
        for limitation in result['limitations']:
            st.write('• '+limitation)
        st.json(packet.get('sources',[]))


def show_watchlist_risk(ticker, row, packet):
    """Show a company-neutral downside bridge for a saved watchlist ticker."""
    st.header(f'Integration & risk — {ticker}')
    st.caption('This bridge uses the selected company’s generic owner-earnings DCF and the ETF core. It does not import ELV insurer assumptions or represent an approved trade.')
    if row and row.get('note'):
        st.write('**Watchlist note:** '+row['note'])
    if not packet:
        st.warning('No retained SEC packet is available for this ticker.')
        st.info('Open Ticker research, fetch the annual facts, and return here to calculate the risk bridge.')
        return
    try:
        portfolio=investment.calculate(st.session_state.portfolio_config)
    except (ValueError,OSError,KeyError) as exc:
        st.error('ETF core could not be calculated: '+str(exc));return
    defaults=generic_valuation.DEFAULTS
    policy=integration.POLICY
    price_date=st.date_input('Reference price date',value=date.today()-timedelta(days=1),max_value=date.today()-timedelta(days=1),key='risk_price_date_'+ticker)
    quote_key='risk_price_quote_'+ticker
    if st.button('Load historical adjusted close',key='load_risk_price_'+ticker):
        try:
            with st.spinner('Loading historical adjusted price…'):
                st.session_state[quote_key]=custom_portfolio.fetch_reference_price(ticker,price_date)
        except ValueError as exc:
            st.session_state.pop(quote_key,None)
            st.error(str(exc))
    quote=st.session_state.get(quote_key)
    if quote and quote.get('requested_date')==price_date.isoformat():
        reference=quote['price']
        st.success(f"Reference price loaded: ${reference:,.2f} adjusted close on {quote['used_date']} (requested {quote['requested_date']}).")
    else:
        reference=0.
        st.info('Choose a date and load its historical adjusted close before calculating the position limit.')
    with st.form('generic_risk_form_'+ticker):
        cols=st.columns(3)
        growth=cols[0].number_input('Forecast growth (%)',-20.,50.,defaults['growth_rate']*100,.5,key='risk_growth_'+ticker)/100
        discount=cols[1].number_input('Discount rate (%)',1.,50.,defaults['discount_rate']*100,.5,key='risk_discount_'+ticker)/100
        terminal=cols[2].number_input('Terminal growth (%)',-5.,20.,defaults['terminal_growth']*100,.25,key='risk_terminal_'+ticker)/100
        years=cols[0].selectbox('Forecast years',[3,5,7,10],index=1,key='risk_years_'+ticker)
        requested=cols[2].number_input(f'Requested {ticker} weight (%)',0.,100.,policy['requested_weight']*100,.25,key='risk_requested_'+ticker)/100
        cap=cols[0].number_input(f'Maximum {ticker} position (%)',0.,100.,policy['position_cap']*100,.25,key='risk_cap_'+ticker)/100
        loss_budget=cols[1].number_input('Scenario loss budget (%)',0.,100.,policy['loss_budget']*100,.25,key='risk_budget_'+ticker)/100
        st.form_submit_button('Apply research risk assumptions')
    settings={'growth_rate':growth,'discount_rate':discount,'terminal_growth':terminal,'forecast_years':years}
    try:
        valuation=generic_valuation.build(packet,settings)
    except ValueError as exc:
        st.error(str(exc));return
    quality=watchlist.screen(packet)
    decision=generic_valuation.decision(valuation,None if reference<=0 else reference,quality['checks'])
    base_value=valuation['scenarios'].get('Base',{}).get('per_share')
    low_value=valuation['scenarios'].get('Low',{}).get('per_share')
    core=portfolio['portfolios'].get('Constrained portfolio')
    scenario_loss=None;max_weight=None;candidate=None;errors=[]
    if reference<=0:
        errors.append('Load a historical adjusted close before calculating a position limit.')
    if base_value is None or low_value is None:
        errors.append('A complete positive owner-earnings DCF and disclosed share count are required.')
    if core is None:
        errors.append('No feasible ETF core is available under the selected portfolio mandate.')
    if not errors:
        stress_value=min(base_value,low_value)
        scenario_loss=min(1.,max(0.,1.-stress_value/reference))
        max_weight=min(cap,loss_budget/scenario_loss) if scenario_loss else cap
        weight=min(requested,max_weight)
        candidate={asset:(1-weight)*value for asset,value in zip(portfolio['config']['tickers'],core['weights'])}
        candidate[ticker]=weight
    show_committee_cards(base_value,portfolio,scenario_loss,max_weight,0)
    st.info(decision['verdict'])
    st.warning(decision['action'])
    if decision['margin_of_safety'] is not None:
        st.metric('Base-case margin vs reference',f"{decision['margin_of_safety']:.1%}")
    st.subheader('Valuation scenarios')
    st.dataframe([{'Scenario':name,
                   'Growth':f"{scenario['growth_rate']:.1%}",
                   'Value / share':'not available' if scenario.get('per_share') is None else f"${scenario['per_share']:,.2f}",
                   'Terminal share':'not available' if scenario.get('terminal_share') is None else f"{scenario['terminal_share']:.1%}"}
                  for name,scenario in valuation['scenarios'].items()],hide_index=True,width='stretch')
    st.subheader('Downside-to-position bridge')
    stress_value=min(base_value,low_value) if base_value is not None and low_value is not None else None
    st.dataframe([{'Metric':'Requested date','Value':price_date.isoformat()},
                  {'Metric':'Price date used','Value':'not loaded' if not quote or quote.get('requested_date')!=price_date.isoformat() else quote['used_date']},
                  {'Metric':'Reference price','Value':'not set' if reference<=0 else f"${reference:,.2f}"},
                  {'Metric':'Stress value / share','Value':'not available' if stress_value is None else f"${stress_value:,.2f}"},
                  {'Metric':'Scenario loss','Value':'WITHHELD' if scenario_loss is None else f"{scenario_loss:.2%}"},
                  {'Metric':'Maximum position weight','Value':'WITHHELD' if max_weight is None else f"{max_weight:.2%}"},
                  {'Metric':'Requested position weight','Value':f"{requested:.2%}"},
                  {'Metric':'Capital authorized','Value':'0%'}],hide_index=True,width='stretch')
    if candidate:
        st.dataframe([{'Asset':asset,'Illustrative weight':f'{weight:.2%}'} for asset,weight in candidate.items()],hide_index=True,width='stretch')
        st.caption('Illustrative weights only. The ETF core is scaled to fund the selected company; combined return, covariance, costs and liquidity are not validated.')
    for error in errors:
        st.write('• '+error)
    st.subheader('Annual-facts quality checks')
    st.dataframe([{'Check':key,'Result':value} for key,value in quality['checks'].items()],hide_index=True,width='stretch')
    with st.expander('Sensitivity, limitations and source provenance'):
        st.dataframe([{'Growth':f"{row['growth_rate']:.1%}",
                       **{key.replace('discount_','r = '):'not available' if value is None else f"${value:,.2f}" for key,value in row.items() if key.startswith('discount_')}}
                      for row in valuation['sensitivity']],hide_index=True,width='stretch')
        for limitation in valuation['limitations']+quality['limitations']:
            st.write('• '+limitation)
        if quote and quote.get('requested_date')==price_date.isoformat():
            st.dataframe([{'Field':'Price source','Value':'Yahoo Finance adjusted close'},
                          {'Field':'Requested date','Value':quote['requested_date']},
                          {'Field':'Trading date used','Value':quote['used_date']},
                          {'Field':'Raw source file','Value':quote['source']['raw_file']}],hide_index=True,width='stretch')
        st.json(packet.get('sources',[]))


if page == 'Committee overview':
    try:
        committee_watchlist=watchlist.load()
    except (ValueError,OSError,KeyError) as exc:
        committee_watchlist=[]
        st.warning('Watchlist could not be loaded: '+str(exc))
    committee_rows={row['ticker']:row for row in committee_watchlist}
    committee_options=list(dict.fromkeys(['ELV']+[row['ticker'] for row in committee_watchlist]))
    committee_ticker=st.selectbox('Company for this committee view',committee_options,key='committee_ticker')
    if committee_ticker!='ELV':
        try:
            committee_packet=retained_company_packet(committee_ticker)
        except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
            committee_packet=None
            st.error('Saved SEC packet could not be read: '+str(exc))
        show_watchlist_committee(committee_ticker,committee_rows.get(committee_ticker),committee_packet)
        st.stop()

if page == 'Corporate analysis':
    try:
        corporate_watchlist=watchlist.load()
    except (ValueError,OSError,KeyError) as exc:
        corporate_watchlist=[]
        st.warning('Watchlist could not be loaded: '+str(exc))
    corporate_rows={row['ticker']:row for row in corporate_watchlist}
    corporate_options=list(dict.fromkeys(['ELV']+[row['ticker'] for row in corporate_watchlist]))
    corporate_ticker=st.selectbox('Company for this corporate research view',corporate_options,key='corporate_ticker')
    if corporate_ticker!='ELV':
        try:
            corporate_packet=retained_company_packet(corporate_ticker)
        except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
            corporate_packet=None
            st.error('Saved SEC packet could not be read: '+str(exc))
        show_watchlist_committee(corporate_ticker,corporate_rows.get(corporate_ticker),corporate_packet,'Corporate analysis')
        st.stop()
    st.header('ELV operating drivers')
    st.caption('Retrospective December 31, 2025 valuation using the subsequently published filing. USD millions except per-share values.')
    with st.form('corporate_form'):
        columns = st.columns(3)
        updated = {}
        for i, (key, spec) in enumerate(corporate.DRIVERS.items()):
            label, _, low, high, step, units, basis, challenge, evidence = spec
            updated[key] = columns[i%3].number_input(label+' ('+units+')', float(low), float(high), float(st.session_state.corporate_inputs[key]), float(step), key='corp_'+key, help=basis)
        if st.form_submit_button('Apply corporate assumptions'):
            st.session_state.corporate_inputs = updated

if page == 'Portfolio construction':
    st.header('U.S. ETF portfolio construction')
    config = st.session_state.portfolio_config
    st.caption('Retained decision date: November 23, 2026. ETF results use historical arithmetic estimates, not future return forecasts.')
    with st.form('portfolio_form'):
        cols=st.columns(3)
        changed=deepcopy(config)
        fields=[('return_premium','Target above Treasury (percentage points)',0.,20.,.5),
                ('additional_annual_cost','Additional annual cost (%)',0.,5.,.25),
                ('return_buffer','Sized durability buffer (percentage points)',0.,10.,.25),
                ('volatility_limit','Annual volatility ceiling (%)',0.,100.,1.),
                ('equity_weight_limit','Maximum VTI allocation (%)',0.,100.,5.),
                ('equity_return_shift','VTI return estimate shift (percentage points)',-50.,50.,.5)]
        for i,(key,label,low,high,step) in enumerate(fields):
            changed[key]=cols[i%3].number_input(label,low,high,float(config[key]*100),step,key='pf_'+key)/100
        changed['window_months']=cols[2].selectbox('Estimation window (months)',[36,60,120],index=[36,60,120].index(config['window_months']))
        if st.form_submit_button('Apply portfolio assumptions'):
            st.session_state.portfolio_config=changed

if page == 'Integration & risk':
    try:
        integration_watchlist=watchlist.load()
    except (ValueError,OSError,KeyError) as exc:
        integration_watchlist=[]
        st.warning('Watchlist could not be loaded: '+str(exc))
    integration_rows={row['ticker']:row for row in integration_watchlist}
    integration_options=list(dict.fromkeys(['ELV']+[row['ticker'] for row in integration_watchlist]))
    integration_ticker=st.selectbox('Company for this risk view',integration_options,key='integration_ticker')
    if integration_ticker!='ELV':
        try:
            integration_packet=retained_company_packet(integration_ticker)
        except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
            integration_packet=None
            st.error('Saved SEC packet could not be read: '+str(exc))
        show_watchlist_risk(integration_ticker,integration_rows.get(integration_ticker),integration_packet)
        st.stop()
    st.header('Corporate downside → ELV position limit')
    st.write('This illustration applies historical ELV downside to a hypothetical position. It scales the ETF core to fund ELV; it does not estimate the combined portfolio return or volatility.')
    with st.form('policy_form'):
        p=deepcopy(st.session_state.policy)
        cols=st.columns(3)
        for col,key,label in zip(cols,['requested_weight','position_cap','loss_budget'],['Requested ELV weight (%)','ELV concentration cap (%)','Portfolio loss budget for this ELV scenario (%)']):
            p[key]=col.number_input(label,0.,100.,float(p[key]*100),.25,key='bridge_'+key)/100
        p['reference_price']=st.number_input('Historical reference price / hypothetical price assumption ($)',.01,100000.,float(p['reference_price']),1.)
        p['reference_date']=st.date_input('Reference price date',date.fromisoformat(p['reference_date'])).isoformat()
        st.caption('The corporate model remains dated December 31, 2025. An incompatible price date stops the bridge; changing this input does not refresh the filing or verify a price.')
        if st.form_submit_button('Apply integration assumptions'):
            st.session_state.policy=p

try:
    report=integration.build(st.session_state.corporate_inputs,st.session_state.portfolio_config,st.session_state.policy)
except (ValueError, OSError, KeyError) as exc:
    st.error('STOP: '+str(exc))
    st.stop()
saved_custom=st.session_state.get('custom_result')
saved_monte_carlo=st.session_state.get('monte_carlo_result')
context=ai_review.context_for(
    report,
    saved_custom.get('result') if isinstance(saved_custom,dict) else None,
    saved_monte_carlo.get('result') if isinstance(saved_monte_carlo,dict) else None)
artifact=st.session_state.get('ai_artifact')
gate=ai_review.effective_gate(artifact,context,st.session_state.get('human_disposition',''),st.session_state.get('human_notes',''))
report['integration']=integration.connect(report['corporate'],report['corporate_downside'],report['portfolio'],st.session_state.policy,gate)
corp=report['corporate']; pf=report['portfolio']; bridge=report['integration']

def show_bridge():
    cols=st.columns(3)
    cols[0].metric('ELV scenario loss', 'WITHHELD' if bridge['scenario_loss_fraction'] is None else f"{bridge['scenario_loss_fraction']:.2%}")
    cols[1].metric('Diagnostic maximum ELV weight','WITHHELD' if bridge['max_elv_weight'] is None else f"{bridge['max_elv_weight']:.2%}")
    cols[2].metric('Capital authorized','0%')
    st.warning(bridge['action'])
    st.write('**System-use verdict: '+bridge['system_verdict']+'**')
    if bridge['illustrative_weights']:
        st.dataframe([{'Asset':k,'Illustrative weight (%)':v*100} for k,v in bridge['illustrative_weights'].items()],hide_index=True,width='stretch')
        st.caption('These are hypothetical weights, not an approved allocation. ETF-only risk metrics do not apply to this combined mix.')
    for reason in bridge['errors']+bridge['review_reasons']:
        st.write('• '+reason)

if page == 'Committee overview':
    st.header('Two decisions, one evidence trail')
    show_committee_cards(None if not corp['valuation'] else corp['valuation']['per_share'],pf,bridge['scenario_loss_fraction'],bridge['max_elv_weight'],bridge['capital_authorized'])
    st.caption('Corporate: December 2025 retrospective valuation. Portfolio: November 2026 information set. These are separate dated analyses, not a current combined forecast.')
    st.warning(bridge['action'])
    st.write('**System-use verdict: '+bridge['system_verdict']+'**')
    if bridge['illustrative_weights']:
        st.dataframe([{'Asset':k,'Illustrative weight (%)':v*100} for k,v in bridge['illustrative_weights'].items()],hide_index=True,width='stretch')
        st.caption('These are hypothetical weights, not an approved allocation. ETF-only risk metrics do not apply to this combined mix.')
    for reason in bridge['errors']+bridge['review_reasons']:
        st.write('• '+reason)
    st.subheader('What you can do')
    st.write('Corporate analysis retains the linked statements, valuation grid, reverse DCF, peer references, and sensitivity ranking. Portfolio construction retains baselines, constrained allocation, the Treasury signal, and stresses. Integration connects corporate downside to a position limit; AI evidence review can hold that recommendation.')

elif page == 'Corporate analysis':
    data=corporate.dashboard(st.session_state.corporate_inputs)
    for warning in corp['warnings']:
        st.warning(warning)
    if corp['valuation']:
        cols=st.columns(3);v=corp['valuation']
        cols[0].metric('Selected value / share',f"${v['per_share']:.2f}")
        cols[1].metric('Terminal value share',f"{v['terminal_share']:.2%}")
        cols[2].metric('Final-year FCFE ($m)',f"{corp['rows'][-1]['fcfe']:,.1f}")
    else:
        st.error('Corporate checks failed. Valuation and integrated sizing withheld.')
    tabs=st.tabs(['Statements','Valuation & scenarios','Sensitivity','Peers & reverse DCF','Checks & evidence'])
    with tabs[0]:
        for group, fields in corporate.GROUPS.items():
            st.subheader(group)
            st.dataframe([{'Line':label,**{str(row['year']):row[key] for row in corp['rows']}} for label,key in fields],hide_index=True,width='stretch')
    with tabs[1]:
        if corp['valid']:
            st.dataframe([{'Saved case':k,'Value / share':r['valuation']['per_share'] if r['valuation'] else None,'Valid':r['valid'],'Assumptions':r['story']} for k,r in data['scenarios'].items()],hide_index=True,width='stretch')
            st.caption('Saved Low/Base/High cases use the original model assumptions; selected controls are shown separately.')
            st.dataframe([{'Cost of equity (%)':r['ke'],**{f'g = {g}%':x for g,x in zip([1,1.5,2,2.5,3,3.5],r['values'])}} for r in data['grid']],hide_index=True,width='stretch')
    with tabs[2]:
        if corp['valid']:
            band=st.selectbox('Sensitivity range',['Alternative local range','Full control range'])
            rows=[{k:r[k] for k in ['label','low_input','high_input','units','valid','value_span','ebit_span','fcfe_span']} for r in data['sensitivity'] if r['band']==band]
            st.dataframe(sorted(rows,key=lambda r:r['value_span'] or 0,reverse=True),hide_index=True,width='stretch')
            st.caption('Each driver varies alone. Invalid endpoints are excluded; ranks depend on the chosen ranges.')
    with tabs[3]:
        if corp['valid']:
            st.json(data['reverse'])
            st.dataframe(data['comps']['rows'],hide_index=True,width='stretch')
            st.write('Peer reference date: '+data['comps']['price_date']+'; earnings: '+data['comps']['earnings_period'])
            st.json({'peer_range':data['comps']['pe_range'],'leave_one_out':data['comps']['leave_one_out']})
            st.warning('Peer and DCF dates differ; do not average them into a same-date target.')
    with tabs[4]:
        st.dataframe(corp['checks'],hide_index=True,width='stretch')
        st.write(corporate.metadata()['limitation'])
        st.json(corporate.SOURCES)
        for key,spec in corporate.DRIVERS.items():
            with st.expander(spec[0]):
                st.write('Basis: '+spec[6]);st.write('Challenge: '+spec[7]);st.write('Evidence needed: '+spec[8])

elif page == 'Portfolio construction':
    st.info(pf['decision'])
    st.caption(f"Raw historical target: {pf['net_return_target']:.2%}. Sized durability-buffer target: {pf['buffer_target']:.2%}. The buffer is a policy margin, not a forward return forecast.")
    if pf['buffer_status'] != 'PASS':
        st.warning('The selected portfolio does not clear the sized durability buffer; its raw historical estimate is not a robust forward-return claim.')
    st.dataframe(investment.table_rows(pf),hide_index=True,width='stretch')
    mix=pf['portfolios']['Constrained portfolio']
    if mix:
        st.bar_chart({'Asset':pf['config']['tickers'],'Weight (%)':[w*100 for w in mix['weights']]},x='Asset',y='Weight (%)')
        metric_cols=st.columns(4)
        metric_cols[0].metric('Gross return',f"{mix['gross_return']:.2%}")
        metric_cols[1].metric('Net return proxy',f"{mix['net_return']:.2%}")
        metric_cols[2].metric('Annual volatility',f"{mix['volatility']:.2%}")
        metric_cols[3].metric('Modeled verdict',mix['modeled_verdict'])
        st.dataframe([{'Asset':ticker,'Weight':f'{weight:.2%}'} for ticker,weight in zip(pf['config']['tickers'],mix['weights'])],hide_index=True,width='stretch')
        st.dataframe([{'Rule':k,'Result':v} for k,v in mix['rules'].items()],hide_index=True,width='stretch')
    else:
        best=pf['best_within_risk']
        st.subheader('Best estimate within the risk limits')
        st.caption('Diagnostic allocation only. The return target remains infeasible, so no allocation is approved.')
        if best:
            metric_cols=st.columns(4)
            metric_cols[0].metric('Gross return',f"{best['gross_return']:.2%}")
            metric_cols[1].metric('Net return proxy',f"{best['net_return']:.2%}")
            metric_cols[2].metric('Annual volatility',f"{best['volatility']:.2%}")
            metric_cols[3].metric('Modeled verdict',best['modeled_verdict'])
            st.dataframe([{'Asset':ticker,'Weight':f'{weight:.2%}'} for ticker,weight in zip(pf['config']['tickers'],best['weights'])],hide_index=True,width='stretch')
            st.dataframe([{'Rule':k,'Result':v} for k,v in best['rules'].items()],hide_index=True,width='stretch')
        else:
            st.warning('No allocation satisfies the risk constraints; review the limits before changing the target.')
    holdout=pf['holdout_validation']
    st.subheader('Earlier-period holdout check')
    st.caption('The selected current-window weights are evaluated on the earlier retained monthly-return window. This is a diagnostic holdout, not proof of future performance.')
    st.dataframe([{'Status':holdout['status'],'Selection window':holdout['selection_window_months'],
                   'Holdout window':holdout['holdout_window_months'],'Net return':None if holdout['net_return'] is None else f"{holdout['net_return']:.2%}",
                   'Volatility':None if holdout['volatility'] is None else f"{holdout['volatility']:.2%}",
                   'First return month':holdout['first_return_month'] or '—','Last return month':holdout['last_return_month'] or '—'}],hide_index=True,width='stretch')
    with st.expander('Treasury signal and source integrity'):
        signal=pf['signal']; source=pf['price_source']
        st.subheader('Treasury signal')
        signal_cols=st.columns(3)
        signal_cols[0].metric('Rate',f"{signal['rate_percent']:.2f}%")
        signal_cols[1].metric('Observation date',signal['observation_date'])
        signal_cols[2].metric('Vintage date',signal['vintage_date'])
        st.dataframe([{'Field':'Series','Value':signal['series']},
                      {'Field':'Decision date','Value':signal['decision_date']},
                      {'Field':'Units','Value':signal['units']},
                      {'Field':'Definition','Value':signal['definition_url']}],hide_index=True,width='stretch')
        st.subheader('Price history used')
        st.dataframe([{'Field':'Window','Value':f"{source['window_months']} months"},
                      {'Field':'First month','Value':source['first_month']},
                      {'Field':'Last month','Value':source['last_month']},
                      {'Field':'Available returns','Value':str(source['available_returns'])},
                      {'Field':'Retrieved date','Value':source['retrieved_date']},
                      {'Field':'Manifest','Value':source['manifest']}],hide_index=True,width='stretch')
    with st.expander('Estimation, cost, constraint and target stresses'):
        stresses=investment.stress_suite(st.session_state.portfolio_config)
        rows=[]
        for name,r in stresses.items():
            m=r['portfolios']['Constrained portfolio']
            rows.append({'Scenario':name,'Status':r['status'],'Net estimate':'—' if m is None else f"{m['net_return']:.2%}",
                         'Volatility':'—' if m is None else f"{m['volatility']:.2%}",
                         'Weights':'—' if m is None else ' · '.join(f'{ticker} {weight:.1%}' for ticker,weight in zip(r['config']['tickers'],m['weights']))})
        st.dataframe(rows,hide_index=True,width='stretch')
    st.warning('Seven-year planning horizon, no scheduled withdrawals. Historical arithmetic estimates are not a seven-year forecast or out-of-sample validation. Rebalancing, taxes, liquidity and actual costs are not established.')

elif page == 'Monte Carlo simulation':
    st.header('Monte Carlo simulation')
    st.caption('Historical monthly bootstrap for the saved “Lowest risk on 10-point grid” portfolio. This is a scenario distribution, not a forecast or probability of investment success.')
    cached_portfolio=st.session_state.get('custom_result')
    portfolio_result=cached_portfolio.get('result') if isinstance(cached_portfolio,dict) else None
    if not portfolio_result:
        st.info('Run “Test portfolio” in Watchlist & portfolio first. The simulation uses that exact price history and its lowest-risk 10-point-grid result.')
    else:
        grid_result=portfolio_result.get('comparisons',{}).get('Lowest risk on 10-point grid')
        if grid_result is None:
            st.warning('The saved portfolio test has no feasible lowest-risk 10-point-grid portfolio. Monte Carlo is withheld.')
        else:
            tickers=portfolio_result['tickers']
            weights=grid_result['weights']
            policy=portfolio_result.get('policy',{})
            st.subheader('Portfolio being simulated')
            st.dataframe([{'Asset':ticker,'Weight':f'{weight:.1%}'} for ticker,weight in zip(tickers,weights)],hide_index=True,width='stretch')
            metric_cols=st.columns(4)
            metric_cols[0].metric('Historical net estimate',f"{grid_result['net_return']:.2%}")
            metric_cols[1].metric('Historical volatility',f"{grid_result['volatility']:.2%}")
            metric_cols[2].metric('Return target',f"{policy.get('target',0.08):.2%}")
            metric_cols[3].metric('Monthly observations',str(portfolio_result['estimate']['observations']))
            with st.form('monte_carlo_form'):
                cols=st.columns(4)
                simulations=cols[0].number_input('Simulations',100,100000,5000,100,key='mc_simulations')
                horizon=cols[1].number_input('Horizon (years)',1,50,7,1,key='mc_horizon')
                annual_cost=cols[2].number_input('Annual cost (%)',0.,100.,float(policy.get('cost',.0025)*100),.05,key='mc_cost')/100
                seed=cols[3].number_input('Random seed',0,2_147_483_647,42,1,key='mc_seed')
                submitted=st.form_submit_button('Run Monte Carlo simulation')
            signature=monte_carlo_signature=(portfolio_result.get('price_csv_sha256'),tuple(weights),int(simulations),int(horizon),annual_cost,int(seed),policy.get('target',.08))
            if submitted:
                try:
                    simulation=monte_carlo.simulate(portfolio_result['selected_price_csv'],weights,int(simulations),int(horizon),annual_cost,policy.get('target',.08),int(seed))
                    st.session_state.monte_carlo_result={'signature':monte_carlo_signature,'result':simulation}
                except ValueError as exc:
                    st.session_state.pop('monte_carlo_result',None)
                    st.error(str(exc))
            cached_simulation=st.session_state.get('monte_carlo_result')
            if cached_simulation and cached_simulation.get('signature')==monte_carlo_signature:
                simulation=cached_simulation['result']
                st.subheader('Simulation results')
                result_cols=st.columns(5)
                result_cols[0].metric('Simulations',str(simulation['simulations']))
                result_cols[1].metric('Median annualized return',f"{simulation['annualized_return']['p50']:.2%}")
                result_cols[2].metric('5th percentile return',f"{simulation['annualized_return']['p5']:.2%}")
                result_cols[3].metric('95th percentile return',f"{simulation['annualized_return']['p95']:.2%}")
                result_cols[4].metric('Probability of loss',f"{simulation['probability_of_loss']:.1%}")
                st.dataframe([{'Statistic':'Terminal value per $1','5th percentile':simulation['terminal_value']['p5'],'Median':simulation['terminal_value']['p50'],'95th percentile':simulation['terminal_value']['p95']},
                              {'Statistic':'Annualized return','5th percentile':simulation['annualized_return']['p5'],'Median':simulation['annualized_return']['p50'],'95th percentile':simulation['annualized_return']['p95']}],hide_index=True,width='stretch')
                st.dataframe(monte_carlo.distribution_rows(simulation),hide_index=True,width='stretch')
                st.bar_chart({'Annualized return range':[row['Annualized return range'] for row in simulation['histogram']],
                             'Simulations':[row['Simulations'] for row in simulation['histogram']]},x='Annualized return range',y='Simulations')
                st.write(f"Probability of meeting the {simulation['target_return']:.2%} annual target: **{simulation['probability_meet_target']:.1%}**")
                st.caption('The model samples complete historical monthly return rows with replacement, preserving the observed cross-asset co-movement. It applies the selected weights each month and does not model transaction costs beyond the annual input, taxes, liquidity, changing correlations, or a maximum loss.')
                st.download_button('Save Monte Carlo results',json.dumps(simulation,indent=2),'monte-carlo-results.json','application/json')
            elif cached_simulation:
                st.info('Simulation settings changed. Run the simulation again to update the result.')

elif page == 'Integration & risk':
    show_bridge()
    st.subheader('Position-limit calculation')
    st.write('The bridge compares the lower selected/low valuation with the reference price, applies the loss budget, and then limits the requested position by the concentration cap.')
    policy_values=bridge['policy']
    st.dataframe([{'Input':'Reference price','Value':f"${policy_values['reference_price']:,.2f}"},
                  {'Input':'Stress value / share','Value':'WITHHELD' if bridge['stress_value_per_share'] is None else f"${bridge['stress_value_per_share']:,.2f}"},
                  {'Input':'Scenario loss','Value':'WITHHELD' if bridge['scenario_loss_fraction'] is None else f"{bridge['scenario_loss_fraction']:.2%}"},
                  {'Input':'Requested weight','Value':f"{policy_values['requested_weight']:.2%}"},
                  {'Input':'Position cap','Value':f"{policy_values['position_cap']:.2%}"},
                  {'Input':'Loss budget','Value':f"{policy_values['loss_budget']:.2%}"},
                  {'Input':'Diagnostic maximum weight','Value':'WITHHELD' if bridge['max_elv_weight'] is None else f"{bridge['max_elv_weight']:.2%}"},
                  {'Input':'Requested scenario loss','Value':'WITHHELD' if bridge['requested_scenario_loss'] is None else f"{bridge['requested_scenario_loss']:.2%}"},
                  {'Input':'Candidate scenario loss','Value':'WITHHELD' if bridge['candidate_scenario_loss'] is None else f"{bridge['candidate_scenario_loss']:.2%}"}],hide_index=True,width='stretch')
    st.caption('If scenario loss is zero, the concentration cap still applies. This scenario budget is not a maximum-loss or probability estimate.')

elif page == 'AI evidence review':
    if st.session_state.pop('clear_genai_key',False):
        st.session_state.genai_session_key=''
    st.header('Interpret the evidence behind the assumptions')
    st.write('Purdue GenAI compares ELV, the core portfolio, and any saved custom 10-point-grid or Monte Carlo results with retained analyst notes. A valid quote proves source matching, not that the interpretation is correct. Personal review and primary-source validation remain necessary.')
    st.caption('No automatic AI calls. This page sends only the displayed evidence and model context when you press Run.')
    with st.expander('Exact evidence and prompt'):
        st.json(context['evidence']);st.code(ai_review.make_prompt(context))
    st.download_button('Download exact prompt',ai_review.make_prompt(context),'capstone-ai-prompt.txt')
    st.text_input('Purdue API key',type='password',key='genai_session_key',help='Held in this local app session only. Never included in reports or saved to a project file.')
    st.text_input('Purdue model ID',value='gemma4:26b-a4b',key='genai_session_model')
    st.caption('The key is sent only to Purdue’s fixed API endpoint when you run the review. Leaving the key blank uses GENAI_API_KEY from the launch environment.')
    if st.button('Clear session API key'):
        # Widget state cannot be changed after rendering; a callback clears it on
        # the next script run through the reset flag below.
        st.session_state.clear_genai_key=True
        st.rerun()
    if st.button('Run Purdue GenAI review'):
        try:
            with st.spinner('Reviewing evidence through Purdue GenAI…'):
                st.session_state.ai_artifact=ai_review.review_evidence(context,st.session_state.genai_session_model,st.session_state.genai_session_key)
            st.session_state.human_notes='';st.session_state.human_disposition='Not reviewed'
            st.rerun()
        except ValueError as exc:
            st.session_state.api_failure=str(exc);st.error(str(exc))
    with st.expander('Manual protocol after API failure'):
        failure=st.text_area('Actual API failure and when it occurred',value=st.session_state.get('api_failure',''))
        model=st.text_input('Actual Purdue model ID used')
        raw=st.text_area('Paste the actual response to the downloaded prompt',height=180)
        if st.button('Validate pasted response'):
            try:
                st.session_state.ai_artifact=ai_review.record_response(raw,context,model,'Manual after API failure',failure)
                st.session_state.human_notes='';st.session_state.human_disposition='Not reviewed'
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
    retained_dir=Path(__file__).resolve().parent/'outputs'/'ai-review'
    retained_files=sorted(retained_dir.glob('*.json'),key=lambda item:item.stat().st_mtime,reverse=True) if retained_dir.exists() else []
    if retained_files:
        st.caption('A retained response is available locally; loading it makes no API call.')
        if st.button('Load retained Purdue artifact (no API call)'):
            try:
                st.session_state.ai_artifact=json.loads(retained_files[0].read_text())
                st.session_state.human_notes='';st.session_state.human_disposition='Not reviewed'
                st.rerun()
            except (OSError,ValueError) as exc:
                st.error('Could not load retained artifact: '+str(exc))
    artifact=st.session_state.get('ai_artifact')
    if artifact:
        if st.button('Recheck saved response (no API call)'):
            st.session_state.ai_artifact=ai_review.revalidate_artifact(artifact)
            st.rerun()
        if artifact['context_sha256'] != ai_review.fingerprint(context):
            st.warning('Settings/evidence changed since this review. It cannot clear the current gate.')
        st.write('Guard: '+artifact['guard'])
        if artifact.get('guard') == 'PASS':
            st.json(artifact['parsed'])
        else:
            st.error(artifact.get('guard_error') or 'Response validation failed.')
        st.write('Recommendation gate: '+ai_review.effective_gate(artifact,context,st.session_state.get('human_disposition',''),st.session_state.get('human_notes','')))
        with st.expander('Original model response and validation history'):
            st.code(artifact['raw_output'])
            if artifact.get('validation_history'):
                st.json(artifact['validation_history'])
        st.selectbox('Your disposition',['Not reviewed','Accepted after source review','Qualified','Corrected','Rejected'],key='human_disposition')
        st.text_area('Your check: exact claim, source, correction or explanation, and decision effect',key='human_notes')
        retained={**artifact,'human_review':{'disposition':st.session_state.get('human_disposition'), 'notes':st.session_state.get('human_notes')}}
        st.download_button('Save complete AI review evidence',json.dumps(retained,indent=2),'capstone-ai-review.json','application/json')
        st.info('Challenges or uncertainty keep the gate on HOLD. Repair the assumptions/evidence and obtain a new review; a checkbox cannot override those findings.')

elif page == 'Reports & validation':
    st.header('Reproduce and preserve the evidence')
    st.download_button('Save complete current run',json.dumps(report,indent=2,allow_nan=False),'capstone-scenario.json','application/json')
    st.download_button('Save visible report',render(report),'capstone-report.md','text/markdown')
    settings={'corporate_inputs':st.session_state.corporate_inputs,'portfolio_config':st.session_state.portfolio_config,'policy':st.session_state.policy}
    st.download_button('Save reproducible settings',json.dumps(settings,indent=2),'capstone-settings.json','application/json')
    st.code('python3 run.py\npython3 run.py --config capstone-settings.json --output-dir outputs/my-run\npython3 -m unittest discover -s tests -v')
    st.write('run.py performs deterministic calculations only and never invokes AI. The original human prediction must be committed and pushed before its selected run; an AI-assisted development test cannot substitute for it.')
    if st.button('Demonstrate corporate cash failure across components'):
        failed=integration.build(st.session_state.corporate_inputs,st.session_state.portfolio_config,st.session_state.policy,fault='cash')
        st.error(failed['integration']['action'])
        st.dataframe([c for c in failed['corporate']['checks'] if not c['pass']],hide_index=True)
        st.json(failed['integration'])
        st.download_button('Save demonstrated failure',json.dumps(failed,indent=2),'capstone-cash-failure.json')
    st.caption('Development diagnostic only. The next normal calculation restores the unmodified model; no source values are overwritten.')
