import sys, unittest, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import build, federated, frontier, research, knowledge, constellation, observatory

class FederatedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build();cls.c=build.load()
        d,q=research.load(cls.c);_,cls.ev=knowledge.load(cls.c,d,q)
        cls.graph=constellation.validate(cls.c,d,q,cls.ev)
        cls.evo=observatory.load(cls.c,q,cls.ev);cls.m=frontier.load()
    def test_types(self):
        records=federated.records(self.graph,self.evo,self.ev,build.resources(),self.m)
        self.assertEqual({r['kind'] for r in records},set(federated.KINDS))
        self.assertEqual(sum(r['kind']=='relation' for r in records),len(self.graph['relations']))
        self.assertEqual(sum(r['kind']=='evolution' for r in records),sum(len(t['stages']) for t in self.evo['tracks'])+len(self.evo['events']))
        self.assertEqual(len(records),len({r['id'] for r in records}))
    def test_localized_index_and_links(self):
        ids=[]
        for lang,path in frontier.LANGS.items():
            html=(build.DIST/path).read_text()
            index=json.loads(re.search(r'<script type="application/json" id="fed-data">(.*?)</script>',html).group(1))['records']
            p=federated.IDs();p.feed(html)
            self.assertTrue(all(r['href'][1:] in p.ids for r in index if r['href'].startswith('#')))
            if lang!='ko':self.assertFalse(frontier.KOREAN.search(''.join(r['title']+r['summary'] for r in index)))
            ids.append([r['id'] for r in index])
        self.assertEqual(ids[0],ids[1]);self.assertEqual(ids[1],ids[2])
    def test_registered_paths(self):
        paths=federated.paths(self.graph,self.evo)
        self.assertEqual({t[-1] for t in paths},{t['id'] for t in self.evo['tracks']})
    def test_cache_and_determinism(self):
        sw=(build.DIST/'sw.js').read_bytes()
        self.assertIn(b'assets/federated.js',sw);self.assertIn(b'assets/federated.css',sw)
        page=(build.DIST/'index.en.html').read_bytes();build.build()
        self.assertEqual(page,(build.DIST/'index.en.html').read_bytes())
        self.assertEqual(sw,(build.DIST/'sw.js').read_bytes())
    def test_draft_only(self):
        r=json.loads((ROOT/'research/templates/RESEARCH_RECORD_V2.json').read_text())
        self.assertEqual(federated.validate_draft(r,self.graph),r)
        r['evidence_level']='MEASURED'
        with self.assertRaises(ValueError):federated.validate_draft(r,self.graph)
    def test_script_escape(self):
        self.assertNotIn('</script>',frontier.json_script({'x':'</script><script>'}))
