import json
import tempfile
import unittest
from pathlib import Path
from exact_score_learning import collect, report


class ExactScoreLearning(unittest.TestCase):
    def test_pregame_only_deduplicated_and_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'data/predictions').mkdir(parents=True)
            g=dict(id=1,start='2099-01-01T20:00:00Z',pHome=.6,pAway=.4,
                   exactScore=dict(home=3,away=2,pScore=.1),pick=dict(home=4,away=2))
            f=dict(model='v4',generatedAt='2099-01-01T19:00:00Z',games=[g])
            path=root/'data/predictions/test.json'
            path.write_text(json.dumps(f))
            rows=collect(root,[])
            self.assertEqual(len(collect(root,rows)),1)
            f['generatedAt']='2099-01-01T20:01:00Z'
            path.write_text(json.dumps(f))
            self.assertEqual(collect(root,rows),rows)
            (root/'data/results_test.json').write_text(json.dumps([dict(id=1,h=3,a=2)]))
            result=report(root,rows)
            self.assertEqual(result['games'],1)
            self.assertEqual(result['modal_hits'],1)
            self.assertEqual(result['primary_hits'],0)
            f['generatedAt']='2099-01-01T19:00:00Z'
            f['games'][0]['exactScore']['pScore']=.2
            path.write_text(json.dumps(f))
            with self.assertRaisesRegex(ValueError,'rewrite'):
                collect(root,rows)


if __name__ == '__main__':
    unittest.main()
