import csv, hashlib, json, sys, tempfile, unittest
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from validate import ROOT, FEATURES, metric, robust_fit, score_z, events, load_record
from fetch_sources import verify_bytes
class TestValidation(unittest.TestCase):
    def test_exact_hash(self):
        b=b'abc'; e={'path':'x','bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob 3\x00abc').hexdigest()}
        verify_bytes(b,e)
        with self.assertRaises(ValueError):verify_bytes(b'abd',e)
    def test_binary_counts(self):
        a=metric(np.array([0,0,1,1]),np.array([0,2,0,2]),1)
        self.assertEqual((a['tn'],a['fp'],a['fn'],a['tp']),(1,1,1,1))
        self.assertEqual((a['recall'],a['fpr'],a['precision'],a['f1']),(.5,.5,.5,.5))
    def test_no_positive_denominator(self):
        a=metric(np.array([0,0]),np.array([0,0]),1)
        self.assertIsNone(a['recall']);self.assertIsNone(a['auroc'])
    def test_threshold_strict(self):
        a=metric(np.array([0,1]),np.array([1,1]),1)
        self.assertEqual(a['fp']+a['tp'],0)
    def test_robust_constant(self):
        x=np.ones((20,8));m,s=robust_fit(x);self.assertTrue(np.isfinite(score_z(x,m,s)).all());self.assertEqual(score_z(x,m,s).max(),0)
    def test_event_delay(self):
        d=pd.DataFrame({'datetime':pd.to_datetime(['2020-01-01 00:00:00','2020-01-01 00:00:02','2020-01-01 00:00:05','2020-01-01 00:00:07']), 'anomaly':[0,1,1,0]})
        self.assertEqual(events(d,np.array([False,False,True,False])),[3.0])
    def test_missed_event(self):
        d=pd.DataFrame({'datetime':pd.date_range('2020-01-01',periods=4,freq='s'),'anomaly':[0,1,0,1]})
        self.assertEqual(events(d,np.array([True,False,True,False])),[None,None])
    def test_bad_schema(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.csv';p.write_text('datetime;Pressure\n2020-01-01 00:00:00;1\n')
            with self.assertRaises(ValueError):load_record(p)
    def test_nonfinite(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.csv';p.write_text(';'.join(['datetime']+FEATURES)+'\n2020-01-01 00:00:00;'+';'.join(['NaN']+['1']*7)+'\n')
            with self.assertRaises(ValueError):load_record(p,True)
    def test_no_temporal_overlap(self):
        b=json.loads((ROOT/'evidence/benchmark.json').read_text())
        self.assertLess(b['train_end'],b['calibration_end']);self.assertLess(b['calibration_end'],b['first_test_start'])
        self.assertEqual(b['normal_source_rows'],b['training_rows']+b['calibration_rows']+b['normal_rows_excluded_to_avoid_test_overlap'])
    def test_all_experiments_accounted(self):
        b=json.loads((ROOT/'evidence/benchmark.json').read_text());c=json.loads((ROOT/'evidence/commissioning.json').read_text())
        self.assertEqual(b['experiments'],c['eligible_experiments']+len(c['rejected_experiments']))
        self.assertEqual(b['evaluation_observations'],c['metrics']['n']+c['commissioning_observations_excluded']+c['rejected_observations'])
    def test_confusion_matrix_totals(self):
        b=json.loads((ROOT/'evidence/benchmark.json').read_text())
        for m in b['models'].values():self.assertEqual(sum(m[k] for k in ['tn','fp','fn','tp']),b['evaluation_observations'])
    def test_gate_failures_preserved(self):
        b=json.loads((ROOT/'evidence/benchmark.json').read_text());c=json.loads((ROOT/'evidence/commissioning.json').read_text())
        self.assertTrue(all(not m['benchmark_gate_pass'] for m in b['models'].values()))
        self.assertFalse(c['metrics']['benchmark_gate_pass']);self.assertIn('HOLD',b['production_decision'])
    def test_kev_no_claimed_exposures(self):
        k=json.loads((ROOT/'evidence/kev_summary.json').read_text())
        with (ROOT/'evidence/kev_watchlist.csv').open() as f:rows=list(csv.DictReader(f))
        self.assertEqual(k['candidate_records'],len(rows));self.assertEqual(k['confirmed_asset_matches'],0)
        self.assertTrue(all(r['disposition']=='INVENTORY_MATCH_REQUIRED' for r in rows))
    def test_replay_scores(self):
        b=json.loads((ROOT/'evidence/benchmark.json').read_text());r=b['replay']
        self.assertTrue(all(x['alert']==(x['score']>r['threshold']) for x in r['rows']))
        self.assertTrue(all(x['elapsed_s']<y['elapsed_s'] for x,y in zip(r['rows'],r['rows'][1:])))
if __name__=='__main__':unittest.main()
