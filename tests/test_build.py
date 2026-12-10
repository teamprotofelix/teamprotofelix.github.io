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
   for k in row:self.assertEqual(row[k],p[k] or '')
 def test_markdown_matches(self):self.assertEqual((ROOT/'resources/PROJECTS.md').read_text(),build.markdown(self.d))
 def test_art(self):
  for p in (build.DIST/'assets').glob('*.webp'):
   b=p.read_bytes();self.assertEqual(b[:4],b'RIFF');self.assertEqual(b[8:12],b'WEBP');self.assertLess(len(b),300000)
  self.assertEqual(len(list((build.DIST/'assets').glob('*.webp'))),len(self.d['categories'])+1)
 def test_output_isolated(self):
  self.assertEqual({p.name for p in build.DIST.iterdir()},{'index.html','404.html','assets','.nojekyll','robots.txt','sitemap.xml','catalog.json','catalog.csv'})
 def test_no_template_tokens(self):self.assertIsNone(re.search(r'@@[A-Z_]+@@',self.html))
 def test_no_private_or_remote_script(self):self.assertNotIn('https://', (ROOT/'site/assets/app.js').read_text());self.assertNotIn('<script src="https:',self.html)
if __name__=='__main__':unittest.main()
