"""Check structure and consistency of supplemental governance artifacts (not a compliance audit)."""
import csv,json,re
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parent
def rows(p):return list(csv.DictReader(p.open()))
checks=[]
def check(name,result):
    checks.append((name,bool(result)))
    if not result:print("FAIL",name)
profile=rows(R/'nist_csf_profile.csv');actions=rows(R/'poam.csv');vendor=rows(R/'vendor_assessment.csv')
base=rows(R.parent/'docs/risk_register.csv');extra=rows(R/'enterprise_risk_supplement.csv');controls=rows(R.parent/'docs/control_traceability.csv')
expected=set("GV.OC GV.RM GV.RR GV.PO GV.OV GV.SC ID.AM ID.RA ID.IM PR.AA PR.AT PR.DS PR.PS PR.IR DE.CM DE.AE RS.MA RS.AN RS.CO RS.MI RC.RP RC.CO".split())
ids={r['action_id']:r for r in actions};risks={r['id'] for r in base+extra}
check('22 distinct CSF categories',len(profile)==22 and {r['category_id'] for r in profile}==expected)
check('six functions',Counter(r['category_id'].split('.')[0] for r in profile)=={'GV':6,'ID':3,'PR':5,'DE':2,'RS':4,'RC':2})
check('21 unique risks and consistent scores',len(risks)==len(base)+len(extra)==21 and all(int(r['inherent'])==int(r['likelihood_1_5'])*int(r['impact_1_5']) for r in base+extra))
check('12 unique actions',len(ids)==len(actions)==12)
check('all risks treated in plan',risks=={x for r in actions for x in r['risk_ids'].split(';')})
for r in profile:
    cat=r['category_id']
    check(f'{cat} evidence levels',0<=int(r['current_level'])<=2 and int(r['target_level'])==3 and int(r['gap'])==3-int(r['current_level']))
    check(f'{cat} evidence exists',all((R / x.strip()).is_file() for x in r['evidence'].split(';')))
    check(f'{cat} action backreference',r['action_id'] in ids and cat in ids[r['action_id']]['csf_ids'].split(';'))
for a in actions:
    ident=a['action_id']; ds=a['dependencies'].split(';') if a['dependencies']!='None' else []
    check(f'{ident} valid references',all(x in ids and x!=ident and int(ids[x]['proposed_day_after_authorization'])<=int(a['proposed_day_after_authorization']) for x in ds) and set(a['risk_ids'].split(';'))<=risks and set(a['csf_ids'].split(';'))<=expected)
    check(f'{ident} remains open',a['status']=='OPEN / NOT AUTHORIZED' and bool(a['closure_evidence']))
def traverse(i,seen):
    if i in seen:return False
    deps=ids[i]['dependencies']
    return deps=='None' or all(traverse(x,seen|{i}) for x in deps.split(';'))
check('acyclic action dependencies',all(traverse(i,set()) for i in ids))
check('supplement risks link to actions/controls',all(set(r['treatment_action'].split(';'))<=set(ids) and all(r['id'] in ids[x]['risk_ids'].split(';') for x in r['treatment_action'].split(';')) and set(r['related_control'].split(';'))<={x['control'] for x in controls} and r['residual']=='Not assessed' for r in extra))
check('vendor weights',sum(int(r['weight_pct']) for r in vendor)==100)
check('vendor scenario unverified',all(int(r['score_0_3'])<=1 for r in vendor))
score=sum(int(r['weight_pct'])*int(r['score_0_3'])/3 for r in vendor);mandatory=sum(r['mandatory']=='Yes' and int(r['score_0_3'])<2 for r in vendor)
check('vendor score and mandatory gaps',round(score,2)==13.33 and mandatory==7 and all(abs(float(r['weighted_points'])-int(r['weight_pct'])*int(r['score_0_3'])/3)<.0001 for r in vendor))
check('vendor decision',score<80 and mandatory>0 and 'DEFER / NOT APPROVED' in (R/'vendor_due_diligence.md').read_text())
for doc in [R.parent/'README.md',*R.glob('*.md')]:
    for link in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if link.startswith(('https:','http:','#')):continue
        check(f'local link {doc.name}: {link}',(doc.parent/link.split('#')[0]).exists())
v=json.loads((R/'v1_1_validation.json').read_text())
check('baseline validation counts',v['original_tests']==66 and v['additional_assertions']==v['additional_passed']==11591 and not v['failures'])
check('baseline scope digest',v['zip_sha256']=='a200d8879f37a6719f59eb4de342ce7892937d8106d8cb80399f269161a36b0f')
summary={"passed":sum(x[1] for x in checks),"checks":len(checks),"failures":[x[0] for x in checks if not x[1]],"current_design_level_1":sum(int(r['current_level'])==1 for r in profile),"current_lab_level_2":sum(int(r['current_level'])==2 for r in profile),"vendor_score":round(score,2),"mandatory_vendor_gaps":mandatory,"production":"HOLD","scope":"Documentation consistency only; not professional audit or field validation."}
print(json.dumps(summary,indent=2))
raise SystemExit(0 if all(x[1] for x in checks) else 1)
