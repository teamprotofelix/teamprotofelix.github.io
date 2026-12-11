import json,re,sys,unittest
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build,frontier,observatory,research,knowledge

class ObservatoryIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build(); cls.c=build.load();rd,rq=research.load(cls.c);_,cls.ev=knowledge.load(cls.c,rd,rq)
        cls.data=observatory.load(cls.c,rq,cls.ev)
    def test_export_and_offline(self):
        path='assets/evolution.json';self.assertEqual(json.loads((build.DIST/path).read_text(encoding='utf-8')),self.data)
        worker=(build.DIST/'sw.js').read_text();paths=json.loads(re.search(r'const PATHS = (\[.*\]);',worker).group(1))
        self.assertTrue({path,'assets/evolution.js','assets/evolution.css'}<=set(paths));self.assertNotIn('recovery.html',paths)
    def test_real_references_and_locales(self):
        class P(HTMLParser):
            def __init__(self,s):super().__init__();self.ids=[];self.refs=[];self.feed(s)
            def handle_starttag(self,t,a):
                a=dict(a)
                if 'id' in a:self.ids.append(a['id'])
                if t=='a' and a.get('href','').startswith('#'):self.refs.append(a['href'][1:])
        for lang,path in frontier.LANGS.items():
            html=(build.DIST/path).read_text(encoding='utf-8');p=P(html)
            self.assertEqual(len(p.ids),len(set(p.ids)));self.assertIn('evolution',p.ids)
            self.assertIn('evolution',p.refs);self.assertTrue(set(p.refs)<=set(p.ids))
            self.assertEqual(html.count('data-evo-status='),sum(len(t['stages']) for t in self.data['tracks'])+len(self.data['events']))
    def test_version_and_catalog_counts(self):
        self.assertEqual(self.c['version'],'0.7.0');self.assertEqual(len(self.c['projects']),50);self.assertEqual(sum(p['featured'] for p in self.c['projects']),12)
