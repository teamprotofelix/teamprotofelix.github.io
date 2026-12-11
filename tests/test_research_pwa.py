import unittest, sys, json, re, struct, copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build,research
class ResearchPWA(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  build.build();cls.catalog=build.load();cls.dom,cls.q=research.load(cls.catalog);cls.html=(build.DIST/'index.html').read_text();cls.sw=(build.DIST/'sw.js').read_text()
 def test_atlas_counts(self):
  self.assertEqual(len(self.dom['domains']),10);self.assertEqual(self.html.count('class="atlas-card"'),10);self.assertEqual(self.html.count('class="question-card"'),len(self.q['questions']))
  for p in self.catalog['projects']:
   self.assertIn(f'id="{research.project_id(p["repo"])}"',self.html)
   self.assertIn(f'data-research="{" ".join(p["domains"])}" data-methods="{" ".join(p["methods"])}" data-stage="{p["stage"]}"',self.html)
 def test_unknown(self):
  unknown=[p for p in self.catalog['projects'] if p['source']=='listing'];self.assertEqual(len(unknown),5)
  for p in unknown:self.assertEqual((p['stage'],p['domains'],p['methods'],p['source_refs'],p['reviewed_at']),('UNKNOWN',[],[],[],None))
 def test_multiple_tags(self):self.assertTrue(any(len(p['domains'])>1 for p in self.catalog['projects']))
 def test_duplicate_domain_rejected(self):
  d=copy.deepcopy(self.dom);d['domains'].append(d['domains'][0]);self.assertRaises(AssertionError,research.load,self.catalog,d,self.q)
 def test_unknown_tag_rejected(self):
  d=copy.deepcopy(self.catalog);d['projects'][0]['domains'].append('no-such-domain');self.assertRaises(AssertionError,research.load,d,self.dom,self.q)
 def test_invalid_question_reference_rejected(self):
  q=copy.deepcopy(self.q);q['questions'][0]['project_ids'].append('not-a-project');self.assertRaises(AssertionError,research.load,self.catalog,self.dom,q)
 def test_duplicate_question_rejected(self):
  q=copy.deepcopy(self.q);q['questions'].append(q['questions'][0]);self.assertRaises(AssertionError,research.load,self.catalog,self.dom,q)
 def test_unmeasured_rejected(self):
  d=copy.deepcopy(self.catalog);d['projects'][0]['stage']='MEASURED';self.assertRaises(AssertionError,research.load,d,self.dom,self.q)
 def test_source_url_rejected(self):
  d=copy.deepcopy(self.catalog);d['projects'][0]['source_refs']=['javascript:alert(1)'];self.assertRaises(AssertionError,research.load,d,self.dom,self.q)
 def test_indexes_match(self):
  self.assertEqual((ROOT/'resources/RESEARCH_INDEX.md').read_text(),research.markdown(self.catalog,self.dom,self.q))
  self.assertEqual(json.loads((build.DIST/'domains.json').read_text()),self.dom);self.assertEqual(json.loads((build.DIST/'questions.json').read_text()),self.q)
 def test_manifest_icons(self):
  m=json.loads((build.DIST/'manifest.webmanifest').read_text());self.assertEqual((m['id'],m['start_url'],m['scope'],m['display']),('./','./','./','standalone'))
  self.assertEqual({(i['sizes'],i['purpose']) for i in m['icons']},{('192x192','any'),('512x512','any'),('512x512','maskable')})
  for i in m['icons']:
   b=(build.DIST/i['src']).read_bytes();self.assertEqual(b[:8],b'\x89PNG\r\n\x1a\n');self.assertEqual(struct.unpack('>II',b[16:24]),tuple(map(int,i['sizes'].split('x'))))
  self.assertEqual(struct.unpack('>II',(build.DIST/'assets/icons/icon-180.png').read_bytes()[16:24]),(180,180))
 def test_cache_allowlist(self):
  paths=json.loads(re.search(r'const PATHS = (\[.*\]);',self.sw).group(1));self.assertEqual(len(paths),len(set(paths)))
  self.assertEqual(set(paths),{'index.html','index.en.html','index.ja.html','manifest.webmanifest','catalog.json','catalog.csv','domains.json','questions.json','resources.json','evidence.json','graph.json','link_snapshot.json'}|{p.relative_to(build.DIST).as_posix() for p in (build.DIST/'assets').rglob('*') if p.is_file()})
  self.assertTrue(all(not p.startswith('/') and '..' not in p.split('/') and (build.DIST/p).is_file() for p in paths));self.assertIn('if (!urls.has(target)) return;',self.sw)
 def test_cache_revision(self):
  self.assertRegex(self.sw,r'const CACHE = PREFIX \+ "[0-9a-f]{24}";');build.build();self.assertEqual(self.sw,(build.DIST/'sw.js').read_text())
  p=build.DIST/'index.html';original=p.read_bytes()
  try:
   p.write_bytes(original+b'\n<!-- revision test -->');build.make_worker();self.assertNotEqual(self.sw,(build.DIST/'sw.js').read_text())
  finally:p.write_bytes(original);build.make_worker()
 def test_pwa_links(self):
  self.assertIn('rel="manifest" href="manifest.webmanifest"',self.html);self.assertIn('rel="apple-touch-icon" href="assets/icons/icon-180.png"',self.html)
  self.assertIn('assets/pwa.js',self.html);self.assertIn('id="pwa-install"',self.html)
if __name__=='__main__':unittest.main()
