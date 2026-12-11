"""Offline reproducible report. Never makes a model/API call."""
import argparse
import json
from pathlib import Path
import integration
from investment import model as investment

ROOT = Path(__file__).resolve().parent


def render(report):
    bridge = report['integration']; corp = report['corporate']; pf = report['portfolio']
    value = corp['valuation']
    sections = ['# Capstone — executed development output',
        'OpenAI GPT-6 through Codex assisted implementation, checks and drafting. Runtime AI gate: '+bridge['ai_gate']+'. '
        'This offline command intentionally makes no AI call and does not load the retained Purdue artifact. I own the analysis and decision. For education, not investment advice.',
        'Generated UTC: '+report['generated_utc']+'; version '+report['version'],
        '**Action:** '+bridge['action'], '**System verdict:** '+bridge['system_verdict']+' for decision use. Capital authorized: 0%.',
        '## Corporate analysis',
        'ELV retrospective valuation date: 2025-12-31; filing publication: 2026-02-06. Later filing evidence means this is not a contemporaneous backtest.',
        'Valuation: '+('WITHHELD' if value is None else f"${value['per_share']:.2f}/share; terminal share {value['terminal_share']:.2%}."),
        'Corporate settings:\n```json\n'+json.dumps(corp['inputs'],indent=2)+'\n```',
        '## Portfolio analysis',
        f"ETF decision date: {pf['config']['decision_date']}; Treasury {pf['signal']['rate']:.2%}; target {pf['net_return_target']:.2%}; "
        f"{pf['config']['window_months']} monthly returns through {pf['price_source']['last_month'][:7]}.",
        investment.markdown_table(investment.table_rows(pf)),
        'Return durability diagnostics: raw target '+f"{pf['net_return_target']:.2%}"+
        '; sized buffer target '+f"{pf['buffer_target']:.2%}"+
        '; buffer status '+pf['buffer_status']+
        '; earlier holdout status '+pf['holdout_validation']['status']+'.',
        'Holdout details:\n```json\n'+json.dumps(pf['holdout_validation'],indent=2)+'\n```',
        'Portfolio settings:\n```json\n'+json.dumps(pf['config'],indent=2)+'\n```',
        '## Corporate-to-investment bridge',
        'The low/selected corporate valuation sets an ELV scenario loss; loss budget divided by loss sets a position limit. '
        'The illustrative ELV weight is funded by scaling the ETF core. This is not an optimized combined portfolio.',
        '```json\n'+json.dumps(bridge,indent=2)+'\n```',
        '## Limits and reversal conditions',
        '\n'.join('- '+x for x in bridge['review_reasons']+bridge['reversal_triggers']),
        'Full inputs, linked statements, source metadata, checks and results: results.json. '
        'No combined return or volatility is claimed. This run is AI-assisted development evidence, not my locked experiment.']
    return '\n\n'.join(sections)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, help='JSON with corporate_inputs, portfolio_config, policy and optional fault')
    parser.add_argument('--output-dir', type=Path, default=ROOT/'outputs')
    args=parser.parse_args()
    config=json.loads(args.config.read_text()) if args.config else {}
    if set(config)-{'corporate_inputs','portfolio_config','policy','fault'}:
        parser.error('Unknown configuration keys; runtime AI cannot be enabled through this command.')
    report=integration.build(**config)
    args.output_dir.mkdir(parents=True,exist_ok=True)
    (args.output_dir/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    (args.output_dir/'visible-output.md').write_text(render(report))
    print('Saved',args.output_dir/'visible-output.md')


if __name__ == '__main__':
    main()
