import tempfile
import unittest
from pathlib import Path
from engine import Engine, WorkflowError

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.e=Engine(Path(self.temp.name)/'test.db')
    def tearDown(self):self.temp.cleanup()
    def test_consent_blocks_generation(self):
        with self.assertRaises(WorkflowError):self.e.generate('noura','en')
    def test_approval_rechecks_permission_and_revokes(self):
        s=self.e.generate('amina','en');self.e.approve(s['id']);self.e.consent('amina',False)
        self.assertEqual(self.e.state()['stories'][0]['status'],'withdrawn')
        with self.assertRaises(WorkflowError):self.e.approve(s['id'])
        with self.assertRaises(WorkflowError):self.e.fan_action(s['id'],'follow')
        self.e.consent('amina',True)
        with self.assertRaises(WorkflowError):self.e.approve(s['id'])
    def test_fan_flow_and_persistence(self):
        s=self.e.generate('leela','en')
        with self.assertRaises(WorkflowError):self.e.fan_action(s['id'],'follow')
        self.e.approve(s['id']);self.e.approve(s['id']);self.e.fan_action(s['id'],'follow')
        reloaded=Engine(Path(self.temp.name)/'test.db')
        self.assertEqual(reloaded.state()['metrics'],{'published':1,'fan_actions':1})
        self.assertEqual(sum(x['type']=='approved' for x in reloaded.state()['events']),1)
    def test_public_article_requires_current_approval_and_permission(self):
        story=self.e.generate('leela','en')
        self.assertIsNone(self.e.public_story(story['id']))
        self.assertIsNone(self.e.public_story('not-a-story-id'))
        self.e.approve(story['id'])
        visible=self.e.public_story(story['id'])
        self.assertEqual(visible['athlete']['name'],'Leela Shah')
        self.assertNotIn('impressions',visible['athlete'])
        self.assertNotIn('trace',visible['story'])
        self.e.consent('leela',False)
        self.assertIsNone(self.e.public_story(story['id']))
    def test_translated_facts_and_provenance(self):
        for lang in ('en','ar','hi'):
            s=self.e.generate('amina',lang)
            self.assertIn('68',s['body']);self.assertIn('42',s['body']);self.assertEqual(s['sources'][0]['id'],'scorecard-amina')
    def test_weights_are_sensitive_and_consent_remains_last(self):
        a=self.e.rank(0)['athletes'];b=self.e.rank(100)['athletes']
        self.assertNotEqual([x['id'] for x in a],[x['id'] for x in b]);self.assertEqual(a[-1]['id'],'noura');self.assertEqual(b[-1]['id'],'noura')
        self.assertAlmostEqual(sum(x['share'] for x in a),100,places=1)
    def test_invalid_inputs(self):
        for val in (float('nan'),-1,101):
            with self.assertRaises(WorkflowError):self.e.rank(val)
        with self.assertRaises(WorkflowError):self.e.generate('unknown','en')
        with self.assertRaises(WorkflowError):self.e.generate('amina','xx')
        with self.assertRaises(WorkflowError):self.e.consent('amina','false')
    def test_reset(self):
        self.e.generate('amina','en');self.e.reset();self.assertEqual(self.e.state()['stories'],[])
    def test_import_validation_atomicity(self):
        from engine import FIXTURES
        import copy
        rows=copy.deepcopy(FIXTURES[:2]);rows[1]['id']=rows[0]['id']
        with self.assertRaises(WorkflowError):self.e.import_dataset(rows)
        self.assertEqual(len(self.e.state()['athletes']),6)
        rows=copy.deepcopy(FIXTURES[:2]);rows[0]['runs']=99
        self.e.import_dataset(rows)
        self.assertIn('99',self.e.generate('amina','en')['body'])
        self.assertEqual(len(self.e.state()['athletes']),2)

if __name__=='__main__':unittest.main()
