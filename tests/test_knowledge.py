import unittest, sys, json, copy, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build,research,knowledge
class KnowledgeTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  build.build();cls.c=build.load();cls.d,cls.q=research.load(cls.c);cls.r=knowledge.read('resources.json');cls.ev=knowledge.read('evidence.json');cls.html=(build.DIST/'index.html').read_text()
 def test_initial_records(self):
  self.assertEqual(len(self.r['resources']),10);self.assertEqual(len(self.ev['evidence']),10);self.assertTrue(all(x['evidence_refs'] and x['stage']=='CONCEPT' for x in self.q['questions']));self.assertTrue(all(x['kind']=='DOCUMENT' for x in self.ev['evidence']))
  self.assertEqual(len(self.c['projects']),50);self.assertEqual(sum(x['featured'] for x in self.c['projects']),12)
 def test_published_exports(self):
  for n,data in [('resources',self.r),('evidence',self.ev)]:self.assertEqual(json.loads((build.DIST/(n+'.json')).read_text()),data)
  self.assertEqual((ROOT/'resources/KNOWLEDGE_INDEX.md').read_text(),build.indexes(self.c)['KNOWLEDGE_INDEX.md'])
 def test_cards_and_links(self):
  self.assertEqual(self.html.count('class="library-card"'),10)
  for x in self.ev['evidence']:
   self.assertIn(f'id="evidence-{x["id"]}"',self.html);self.assertIn(f'href="#evidence-{x["id"]}"',self.html);self.assertIn(x['source_url'],self.html);self.assertIn(x['source_blob'],self.html)
 def test_public_only(self):
  for field,value in [('visibility','private'),('review_status','draft'),('review_status','pending')]:
   for key in ('resources','evidence'):
    r,ev=copy.deepcopy(self.r),copy.deepcopy(self.ev);(r if key=='resources' else ev)[key][0][field]=value
    with self.assertRaises(ValueError):knowledge.load(self.c,self.d,self.q,r,ev)
 def test_unknown_field(self):
  r=copy.deepcopy(self.r);r['resources'][0]['private_notes']='private-marker'
  with self.assertRaises(ValueError):knowledge.load(self.c,self.d,self.q,r,self.ev)
 def test_duplicate_id(self):
  ev=copy.deepcopy(self.ev);ev['evidence'].append(ev['evidence'][0]);self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,self.r,ev)
 def test_source_reject(self):
  for url in ('javascript:alert(1)','https://github.com/teamprotofelix/peqrule/blob/main/README.md','https://evil.example/README.md','../private.md'):
   r=copy.deepcopy(self.r);r['resources'][0]['path_or_url']=url;self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,r,self.ev)
 def test_source_mismatch(self):
  ev=copy.deepcopy(self.ev);ev['evidence'][0]['source_commit']='0'*40;self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,self.r,ev)
 def test_dangling_resource(self):
  ev=copy.deepcopy(self.ev);ev['evidence'][0]['resource_id']='missing';self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,self.r,ev)
 def test_question_backlink(self):
  q=copy.deepcopy(self.q);q['questions'][0]['evidence_refs']=[];self.assertRaises(ValueError,knowledge.load,self.c,self.d,q,self.r,self.ev)
 def test_project_backlink(self):
  c=copy.deepcopy(self.c);next(x for x in c['projects'] if x['repo']=='peqrule')['evidence_refs']=[];self.assertRaises(ValueError,knowledge.load,c,self.d,self.q,self.r,self.ev)
 def test_unrelated_question(self):
  ev=copy.deepcopy(self.ev);ev['evidence'][0]['question_ids']=['causal-universe'];self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,self.r,ev)
 def test_unverified_measurement(self):
  ev=copy.deepcopy(self.ev);ev['evidence'][0]['kind']='MEASURED';self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,self.r,ev)
 def test_unknown_project(self):
  r=copy.deepcopy(self.r);r['resources'][0]['project_ids']=['family'];self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,r,self.ev)
 def test_date_validation(self):
  r=copy.deepcopy(self.r);r['resources'][0]['checked_at']='2026-02-31';self.assertRaises(ValueError,knowledge.load,self.c,self.d,self.q,r,self.ev)
 def test_html_escaping(self):
  r=copy.deepcopy(self.r);r['resources'][0]['title']='<script>bad()</script>';rv,ev=knowledge.load(self.c,self.d,self.q,r,self.ev);html=knowledge.render(self.c,self.d,self.q,rv,ev);self.assertIn('&lt;script&gt;bad()',html);self.assertNotIn('<script>bad()',html)
 def test_recovery_network_only(self):
  sw=(build.DIST/'sw.js').read_text();paths=json.loads(re.search(r'const PATHS = (\[.*\]);',sw).group(1));self.assertIn('resources.json',paths);self.assertIn('evidence.json',paths);self.assertNotIn('recovery.html',paths);self.assertNotIn('recovery.js',paths);self.assertTrue((build.DIST/'recovery.html').is_file());self.assertTrue((build.DIST/'recovery.js').is_file());self.assertFalse((build.DIST/'retire_worker.js').exists());self.assertFalse((build.DIST/'research').exists());self.assertFalse((build.DIST/'docs').exists())
if __name__=='__main__':unittest.main()
