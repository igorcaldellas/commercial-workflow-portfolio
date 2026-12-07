import copy
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import load_source, transform, run, clean_events

class PipelineTests(unittest.TestCase):
    def test_metrics_reconcile(self):
        tables, m, rejected = transform(load_source())
        self.assertEqual((m['companies'], m['contacts'], m['deals']), (30,120,50))
        self.assertEqual((m['open_deals'],m['won'],m['lost']), (36,8,6))
        self.assertAlmostEqual(m['win_rate'], 8/14)
        self.assertEqual((m['reached'],m['replies'],m['meetings_booked'],m['meetings_held']), (120,40,24,18))
        self.assertEqual({x['reason'] for x in rejected}, {'duplicate_event','orphan_contact'})
        self.assertEqual(len(tables['Events']),160)

    def test_duplicate_conflict_is_not_silently_dropped(self):
        one={'id':'E1','contact_id':'C1','date':'2026-11-01','type':'reply','channel':'Email'}
        two={**one,'type':'outreach'}
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            clean_events([one,two],{'C1'})

    def test_invalid_deal_link_and_negative_amount(self):
        s=load_source();s['deals'][0]['companyId']='MISSING'
        with self.assertRaisesRegex(ValueError,'foreign key'):transform(s)
        s=load_source();s['deals'][0]['amount']=-1
        with self.assertRaisesRegex(ValueError,'Negative'):transform(s)

    def test_reject_non_synthetic_input(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.json';s=load_source();s['synthetic']=False
            p.write_text(json.dumps(s))
            with self.assertRaisesRegex(ValueError,'synthetic'):load_source(p)
            s['synthetic']=True;s['contacts'][0]['Email']='person@invalid.test'
            p.write_text(json.dumps(s))
            with self.assertRaisesRegex(ValueError,'example.com'):load_source(p)

    def test_repeated_run_does_not_append_or_change_hashes(self):
        with tempfile.TemporaryDirectory() as d:
            first=run(d);manifest=(Path(d)/'manifest.json').read_bytes()
            self.assertEqual(first,run(d))
            self.assertEqual(manifest,(Path(d)/'manifest.json').read_bytes())
            with closing(sqlite3.connect(Path(d)/'analytics.sqlite')) as db:
                self.assertEqual(db.execute('select count(*) from Events').fetchone()[0],160)
                self.assertEqual(db.execute("select count(*) from Deals where outcome='won'").fetchone()[0],8)

if __name__=='__main__':unittest.main()
