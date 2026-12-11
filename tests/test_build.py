import unittest, sys, json, csv, re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.refs=[];self.projects=0;self.featured=0;self.domains=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);cls=a.get('class','').split()
  if 'id' in a:self.ids.append(a['id'])
  if 'project' in cls:self.projects+=1
  if 'feature' in cls:self.featured+=1
  if 'domain-card' in cls:self.domains+=1
  for key in ('href','src'):
   if a.get(key):self.refs.append(a[key])
  if a.get('target')=='_blank':assert {'noopener','noreferrer'}<=set(a.get('rel','').split())
class TestBuild(unittest.TestCase):
 @classmethod
 def setUpClass(cls):build.build();cls.d=build.load();cls.html=(build.DIST/'index.html').read_text();cls.p=Parser();cls.p.feed(cls.html)
 def test_counts(self):
  self.assertEqual(self.p.projects,len(self.d['projects']));self.assertEqual(self.p.featured,sum(x['featured'] for x in self.d['projects']));self.assertEqual(self.p.domains,len(self.d['categories']))
 def test_unique_ids(self):self.assertEqual(len(set(self.p.ids)),len(self.p.ids))
 def test_links(self):
  for ref in self.p.refs:
   u=urlsplit(ref)
   if u.netloc:self.assertEqual(u.scheme,'https');continue
   if u.path:self.assertTrue((build.DIST/u.path.lstrip('/')).is_file(),ref)
   if u.fragment:self.assertIn(u.fragment,self.p.ids)
 def test_catalog_json(self):self.assertEqual(json.loads((build.DIST/'catalog.json').read_text()),self.d)
 def test_catalog_csv(self):
  with (build.DIST/'catalog.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
  self.assertEqual(len(rows),len(self.d['projects']));self.assertEqual([x['repo'] for x in rows],[x['repo'] for x in self.d['projects']])
  for row,p in zip(rows,self.d['projects']):
   for k in row:
    if isinstance(p[k],list):self.assertEqual(json.loads(row[k]),p[k])
    else:self.assertEqual(row[k],p[k] or '')
 def test_markdown_matches(self):self.assertEqual((ROOT/'resources/PROJECTS.md').read_text(),build.markdown(self.d))
 def test_art(self):
  for p in (build.DIST/'assets').glob('*.webp'):
   b=p.read_bytes();self.assertEqual(b[:4],b'RIFF');self.assertEqual(b[8:12],b'WEBP');self.assertLess(len(b),300000)
  self.assertEqual(len(list((build.DIST/'assets').glob('*.webp'))),len(self.d['categories'])+1)
 def test_output_isolated(self):
  self.assertEqual({p.name for p in build.DIST.iterdir()},{'index.html','index.en.html','index.ja.html','404.html','assets','.nojekyll','robots.txt','sitemap.xml','catalog.json','catalog.csv','domains.json','questions.json','manifest.webmanifest','sw.js','resources.json','evidence.json','recovery.html','recovery.js','graph.json','link_snapshot.json'})
 def test_no_template_tokens(self):self.assertIsNone(re.search(r'@@[A-Z_]+@@',self.html))
 def test_no_private_or_remote_script(self):self.assertNotIn('https://', (ROOT/'site/assets/app.js').read_text());self.assertNotIn('<script src="https:',self.html)
 def test_mission_order(self):
  order=['top','mission','method','atlas','questions','constellation','domains','featured','catalog','knowledge','pwa']
  self.assertEqual([x for x in self.p.ids if x in order],order)
  self.assertIn('Beyond Human Boundaries',self.html)
  self.assertIn('범학문적',self.html)
  for field in ['특허','공공행정','현대물리학','금융','게임','세계관','디자인','미학','기호학','심리학']:
   self.assertIn(field,self.html)
 def test_inquiry_sequence(self):
  block=self.html.split('<ol class="inquiry-grid">',1)[1].split('</ol>',1)[0]
  self.assertEqual(re.findall(r'<h3>([A-Z]+) <small>',block),['ASK','MODEL','BUILD','TEST','REFLECT','SHARE'])
  self.assertIn('SHARE → ASK',self.html)
 def test_public_document_links(self):
  for name in ['VISION','CHARTER','RESEARCH_METHOD','IMPLEMENTATION_PLAN','ARCHITECTURE','ROADMAP']:
   path=f'docs/{name}.md'
   self.assertTrue((ROOT/path).is_file(),path)
   self.assertIn(build.BASE+path,self.p.refs)
   self.assertIn(f']({path})',(ROOT/'README.md').read_text())
  for path in self.p.refs:
   if path.startswith(build.BASE):self.assertTrue((ROOT/path.removeprefix(build.BASE)).is_file(),path)
 def test_release_version(self):
  v=self.d['version'];self.assertEqual((ROOT/'VERSION').read_text().strip(),v)
  self.assertIn(f'version-{v}-blue',(ROOT/'README.md').read_text())
  self.assertIn(f'## v{v} ·',(ROOT/'CHANGELOG.md').read_text())
  self.assertIn(f'<strong>v{v}</strong>',self.html)
if __name__=='__main__':unittest.main()
