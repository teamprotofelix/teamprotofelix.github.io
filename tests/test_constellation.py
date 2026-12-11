import unittest,sys,copy,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build,research,knowledge,constellation as cg
class GraphTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  build.build();cls.c=build.load();cls.d,cls.q=research.load(cls.c);_,cls.ev=knowledge.load(cls.c,cls.d,cls.q);cls.raw=cg.read();cls.g=cg.validate(cls.c,cls.d,cls.q,cls.ev)
 def validate(self,r):return cg.validate(self.c,self.d,self.q,self.ev,r)
 def test_counts(self):
  self.assertEqual(len(self.g['nodes']),80);self.assertEqual(len({x['id'] for x in self.g['nodes']}),80)
  self.assertEqual({x['relation_type'] for x in self.g['relations']},set(cg.TYPES))
 def test_exports(self):
  self.assertEqual(json.loads((build.DIST/'graph.json').read_text()),self.g)
  self.assertEqual((ROOT/'resources/RELATIONS_INDEX.md').read_text(),cg.markdown(self.g))
  html=(build.DIST/'index.html').read_text();self.assertEqual(json.loads(re.search(r'<script type="application/json" id="constellation-data">(.*?)</script>',html).group(1)),self.g)
 def test_unknown_isolated(self):
  unknown={x['id'] for x in self.g['nodes'] if x['status']=='UNKNOWN'};self.assertEqual(len(unknown),5);self.assertFalse(any(x['from'] in unknown or x['to'] in unknown for x in self.g['relations']))
 def test_duplicates(self):
  r=copy.deepcopy(self.raw);r['relations'].append(r['relations'][0]);self.assertRaises(ValueError,self.validate,r)
 def test_dangling(self):
  r=copy.deepcopy(self.raw);r['relations'][0]['from']='domain:nonexistent';self.assertRaises(ValueError,self.validate,r)
 def test_missing_edge(self):
  r=copy.deepcopy(self.raw);r['relations'].pop(0);self.assertRaises(ValueError,self.validate,r)
 def test_forged_documentary_edge(self):
  r=copy.deepcopy(self.raw);x=next(x for x in r['relations'] if x['relation_type']=='documented');x['evidence_ref']='ev-nonexistent';self.assertRaises(ValueError,self.validate,r)
 def test_proposal_evidence_rejected(self):
  r=copy.deepcopy(self.raw);x=next(x for x in r['relations'] if x['relation_type']=='proposed');x['evidence_ref']='ev-peq';self.assertRaises(ValueError,self.validate,r)
 def test_html_safe(self):
  g=copy.deepcopy(self.g);g['nodes'][0]['title']='</script><script>oops()</script>';s=cg.render(g);self.assertNotIn('</script><script>oops()',s);self.assertIn('\\u003c/script\\u003e',s)
 def test_no_network_requirement(self):
  self.assertIn('constellation-fallback',cg.render(self.g));self.assertIn('graph.json',(build.DIST/'sw.js').read_text());self.assertIn('link_snapshot.json',(build.DIST/'sw.js').read_text())
if __name__=='__main__':unittest.main()
