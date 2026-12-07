"""Development checks; none are the student's AI-off prediction/run."""
from copy import deepcopy
from datetime import date
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import ai_review
import company_facts
import custom_portfolio
import integration
import watchlist
from corporate import model as corporate
from investment import model as investment
from investment.market_data import read_market


class SystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=integration.build()

    def test_preserved_corporate_logic(self):
        r=self.report['corporate']
        self.assertAlmostEqual(r['valuation']['per_share'],365.23895395950603)
        for row in r['rows']:
            self.assertAlmostEqual(row['assets'],row['liabilities']+row['equity']+row['nci'])
            self.assertAlmostEqual(row['cash']-row['opening_cash'],row['cfo']+row['cfi']+row['cff'])
        known=corporate.equity_dcf([100.]*5,.10,0.,100.,10.)
        self.assertAlmostEqual(known['per_share'],100.)
        dashboard=corporate.dashboard()
        self.assertEqual(len(dashboard['sensitivity']),24)
        self.assertEqual(set(dashboard['scenarios']),{'Low','Base','High'})
        self.assertAlmostEqual(dashboard['reverse']['value'],350.55,places=5)

    def test_preserved_portfolio_and_independent_math(self):
        import numpy as np
        p=self.report['portfolio']; selected=p['portfolios']['Constrained portfolio']
        self.assertEqual(selected['weights'],[.35,0,0,.65])
        self.assertAlmostEqual(p['net_return_target'],.0834)
        prices=np.genfromtxt(ROOT/'investment/sources/market/prices.csv',delimiter=',',skip_header=1)[:,1:]
        monthly=(prices[1:]/prices[:-1]-1)[-60:]
        means=monthly.mean(axis=0)*12;cov=np.cov(monthly.T)*12
        w=np.array(selected['weights'])
        self.assertAlmostEqual(selected['net_return'],float(w@means)-.0025)
        self.assertAlmostEqual(selected['volatility'],float(np.sqrt(w@cov@w)))
        self.assertEqual(len(investment.stress_suite()),6)

    def test_material_bridge_known_answer_and_funding(self):
        current=deepcopy(self.report['corporate']); low=deepcopy(current)
        low['valuation']['per_share']=70.
        p=dict(integration.POLICY,reference_price=100.,loss_budget=.01,position_cap=.10,requested_weight=.05)
        bridge=integration.connect(current,low,self.report['portfolio'],p,'REVIEWED')
        self.assertAlmostEqual(bridge['scenario_loss_fraction'],.30)
        self.assertAlmostEqual(bridge['max_elv_weight'],1/30)
        self.assertAlmostEqual(sum(bridge['illustrative_weights'].values()),1.)
        self.assertAlmostEqual(bridge['candidate_scenario_loss'],.01)
        self.assertIn('REVISE',bridge['action'])
        self.assertIsNone(bridge['combined_volatility'])
        low['valuation']['per_share']=50.
        worsened=integration.connect(current,low,self.report['portfolio'],p,'REVIEWED')
        self.assertAlmostEqual(worsened['max_elv_weight'],.02)

    def test_shared_failure_propagation_and_recovery(self):
        bad=integration.build(fault='cash')
        self.assertFalse(bad['corporate']['valid'])
        self.assertIsNone(bad['integration']['illustrative_weights'])
        self.assertEqual(bad['integration']['system_verdict'],'REVISE')
        date_bad=integration.build(policy=dict(integration.POLICY,reference_date='2026-11-23'))
        self.assertFalse(date_bad['integration']['valid'])
        self.assertIsNone(date_bad['integration']['max_elv_weight'])
        self.assertTrue(integration.build()['integration']['valid'])

    def test_infeasible_core_and_invalid_policy(self):
        bad=integration.build(portfolio_config=dict(investment.load_config(),volatility_limit=0.))
        self.assertIsNone(bad['integration']['illustrative_weights'])
        for value in [True,float('nan'),-1.,1.1]:
            with self.assertRaises(ValueError):integration.validate_policy(dict(integration.POLICY,requested_weight=value))

    def test_source_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'investment/sources',root/'sources')
            path=root/'sources/market/prices.csv';path.write_text(path.read_text()+'\n')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):read_market('2026-11-23',60,root)

    def synthetic_response(self,assessment='supports'):
        context=ai_review.context_for(self.report)
        raw=json.dumps({'findings':[{'source_id':s['id'],'quote':s['text'][:60],
                'assessment':assessment,'rationale':'Synthetic test fixture explaining an assumption without making a factual claim.'} for s in context['evidence']]})
        return context,raw

    def test_ai_guard_context_and_hold(self):
        context,raw=self.synthetic_response()
        record=ai_review.record_response(raw,context,'synthetic-test-only','Purdue API')
        self.assertEqual(record['guard'],'PASS')
        self.assertEqual(ai_review.effective_gate(record,context),'PENDING')
        self.assertEqual(ai_review.effective_gate(record,context,'Accepted after source review','Synthetic review notes sufficiently long for this development test.'),'REVIEWED')
        changed=deepcopy(context);changed['integration_policy']['loss_budget']=.02
        self.assertEqual(ai_review.effective_gate(record,changed),'PENDING')
        context,raw=self.synthetic_response('challenges')
        record=ai_review.record_response(raw,context,'synthetic-test-only','Purdue API')
        self.assertEqual(ai_review.effective_gate(record,context,'Accepted after source review','A lengthy checkbox override must not bypass a material challenge.'),'HOLD')
        bad=json.loads(raw);bad['findings'][0]['quote']='Invented quotation absent from the retained sources.'
        self.assertEqual(ai_review.record_response(json.dumps(bad),context,'synthetic','Purdue API')['guard'],'FAIL')
        with self.assertRaises(ValueError):ai_review.record_response(raw,context,'synthetic','Manual after API failure','')

    def test_ai_call_request_and_response_guard(self):
        context,raw=self.synthetic_response('uncertain')
        class Response:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return json.dumps({'choices':[{'message':{'content':raw}}]}).encode()
        with patch.dict('os.environ',{'GENAI_API_KEY':'synthetic-not-a-real-key','GENAI_MODEL':'test-model'}), patch('ai_review.request.build_opener') as opener:
            opener.return_value.open.return_value=Response()
            record=ai_review.review_evidence(context)
            req=opener.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url,ai_review.ENDPOINT)
            self.assertEqual(json.loads(req.data)['messages'][0]['content'],ai_review.make_prompt(context))
            self.assertEqual(record['gate'],'HOLD')
            self.assertNotIn('synthetic-not-a-real-key',json.dumps(record))
            direct=ai_review.review_evidence(context,'explicit-model','session-only-test-key')
            direct_req=opener.return_value.open.call_args.args[0]
            self.assertEqual(direct_req.get_header('Authorization'),'Bearer session-only-test-key')
            self.assertEqual(direct['model'],'explicit-model')
            self.assertNotIn('session-only-test-key',json.dumps(direct))

    def test_watchlist_persistence_and_screen(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'list.json'
            watchlist.save('elv','watch',path=path);watchlist.save('ELV','updated',path=path)
            self.assertEqual(len(watchlist.load(path)),1)
            self.assertEqual(watchlist.load(path)[0]['note'],'updated')
            watchlist.remove('ELV',path);self.assertEqual(watchlist.load(path),[])
        packet=company_facts.analyze(json.loads((ROOT/'sources/NVDA-companyfacts.json').read_text()),'NVDA')
        self.assertEqual(len(packet['rows']),5)
        self.assertIn('DEFER investment',watchlist.screen(packet)['investment_action'])
        with self.assertRaises(ValueError):watchlist.save('../escape')

    def test_custom_portfolio_matches_original(self):
        p=self.report['portfolio'];c=p['config']
        text=(ROOT/'investment/sources/market/prices.csv').read_text()
        result=custom_portfolio.evaluate_csv(text,c['tickers'],[.35,0,0,.65],target=.0834)
        actual=result['comparisons']['Your weights'];expected=p['portfolios']['Constrained portfolio']
        self.assertAlmostEqual(actual['volatility'],expected['volatility'])
        self.assertAlmostEqual(actual['net_return'],expected['net_return'])
        one=custom_portfolio.evaluate_csv(text,['VTI'],[1.])
        self.assertEqual(one['comparisons']['Your weights']['weights'],[1.])
        with self.assertRaises(ValueError):custom_portfolio.evaluate_csv(text,c['tickers'],[.5,.5,.5,.5])
        with self.assertRaises(ValueError):custom_portfolio.evaluate_csv(text,['ELV'],[1.])
        broken=text.splitlines();del broken[-10]
        with self.assertRaises(ValueError):custom_portfolio.evaluate_csv('\n'.join(broken),c['tickers'],[.25]*4)

    def test_price_parser_and_missing_data(self):
        raw=json.loads((ROOT/'investment/sources/market/VTI.json').read_text())
        values=custom_portfolio.month_prices(raw,'VTI',date(2026,11,23))
        self.assertEqual(len(values),121)
        with self.assertRaises(ValueError):custom_portfolio.month_prices(raw,'ELV')
        bad=deepcopy(raw);bad['chart']['result'][0]['indicators']['adjclose'][0]['adjclose'][0]=None
        with self.assertRaises(ValueError):custom_portfolio.month_prices(bad,'VTI',date(2026,11,23))

    def test_standalone_offline_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'capstone'
            shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('__pycache__','.venv','local','outputs'))
            result=subprocess.run([sys.executable,'run.py'],cwd=dest,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)
            data=json.loads((dest/'outputs/results.json').read_text())
            self.assertEqual(data['integration']['capital_authorized'],0)
            self.assertIn('scenario_loss_fraction',data['integration'])


class InterfaceTests(unittest.TestCase):
    def test_all_workspaces_and_edits(self):
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=30).run()
        self.assertFalse(app.exception)
        for page in app.sidebar.radio[0].options:
            app.sidebar.radio[0].set_value(page).run()
            self.assertFalse(app.exception,page+str(app.exception))
        app.sidebar.radio[0].set_value('Corporate analysis').run()
        app.number_input(key='corp_margin_shift').set_value(.5)
        next(b for b in app.button if b.label=='Apply corporate assumptions').click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any(m.value=='$378.82' for m in app.metric))
        app.sidebar.radio[0].set_value('Watchlist & portfolio').run()
        next(b for b in app.button if b.label=='Test portfolio').click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any('REVISE' in x.value or 'PAPER' in x.value for x in app.info))
        app.sidebar.radio[0].set_value('Reports & validation').run()
        next(b for b in app.button if b.label=='Demonstrate corporate cash failure across components').click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any('WITHHOLD' in x.value for x in app.error))


if __name__=='__main__':unittest.main()
