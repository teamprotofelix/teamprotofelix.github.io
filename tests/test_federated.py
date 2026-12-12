import sys, unittest, json, re, unicodedata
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

    def index(self,lang):
        html=(build.DIST/frontier.LANGS[lang]).read_text()
        return {r['id']:r for r in json.loads(re.search(r'<script type="application/json" id="fed-data">(.*?)</script>',html).group(1))['records']}

    def test_real_project_search_metadata_all_locales(self):
        rd,_=research.load(self.c)
        domain=next(d for d in rd['domains'] if d['id']=='physics')
        project=next(p for p in self.c['projects'] if p['repo']=='AI_Spacetime_Lab')
        method=next(d for d in rd['methods'] if d['id']==project['methods'][0])
        norm=lambda s:unicodedata.normalize('NFKC',s).lower()
        for lang in frontier.LANGS:
            r=self.index(lang)['project:AI_Spacetime_Lab']
            self.assertIn('physics',[d['id'] for d in r['related_domains']])
            self.assertEqual(next(d['title'] for d in r['related_domains'] if d['id']=='physics'),frontier.t(domain['title'],lang,self.m))
            self.assertEqual(r['related_projects'][0]['id'],project['repo'])
            for query_lang in frontier.LANGS:
                for query in (frontier.t(domain['title'],query_lang,self.m),frontier.t(method['title'],query_lang,self.m),frontier.t(project['title'],query_lang,self.m)):
                    self.assertIn(norm(query),norm(r['search']),(lang,query))
            self.assertIn(method['id'],[v['id'] for v in r['methods']])

    def test_registered_context_and_source_roles(self):
        rd,rq=research.load(self.c)
        question=next(q for q in rq['questions'] if q['id']=='causal-universe')
        for lang in frontier.LANGS:
            by=self.index(lang)
            row=by['question:causal-universe']
            self.assertEqual([d['id'] for d in row['related_domains']],question['domain_ids'])
            self.assertEqual([p['id'] for p in row['related_projects']],question['project_ids'])
            for track in self.evo['tracks']:
                for stage in track['stages']:
                    item=by['evo-'+track['id']+'-'+stage['phase']]
                    self.assertEqual(item['source_role'],'documentary' if stage['phase']=='evidence' else 'background')
                    self.assertEqual(item['status'],stage['status'])
                    self.assertEqual(item['status_label'],observatory.LABELS[stage['status']][federated.LANGS.index(lang)])
                    self.assertIn(track['project'],[p['id'] for p in item['related_projects']])
            unknown=next(p for p in self.c['projects'] if p['stage']=='UNKNOWN')
            self.assertEqual(by['project:'+unknown['repo']]['related_domains'],[])
            self.assertEqual(by['project:'+unknown['repo']]['methods'],[])
