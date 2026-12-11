import unittest, sys, json, re, copy
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build,frontier,research,knowledge,constellation

class Page(HTMLParser):
    def __init__(self,s):
        super().__init__();self.tags=[];self.visible=[];self.script=False;self.feed(s)
    def handle_starttag(self,t,a):
        self.tags.append((t,dict(a)))
        if t=='script':self.script=True
    def handle_endtag(self,t):
        if t=='script':self.script=False
    def handle_data(self,s):
        if not self.script:self.visible.append(s)
    def ids(self):return {a['id'] for _,a in self.tags if 'id' in a}
    def get(self,tag,**kwargs):return [a for t,a in self.tags if t==tag and all(a.get(k)==v for k,v in kwargs.items())]

class FrontierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build();cls.c=build.load();cls.m=frontier.load();cls.html={l:(build.DIST/p).read_text() for l,p in frontier.LANGS.items()};cls.pages={l:Page(s) for l,s in cls.html.items()}
    def test_locale_metadata(self):
        for l,p in self.pages.items():
            self.assertEqual(p.get('html')[0]['lang'],l)
            self.assertEqual(p.get('link',rel='canonical')[0]['href'],frontier.URL+('' if l=='ko' else frontier.LANGS[l]))
            self.assertEqual({a['hreflang'] for a in p.get('link',rel='alternate')},{'ko','en','ja','x-default'})
            self.assertEqual(p.get('meta',property='og:locale')[0]['content'],{'ko':'ko_KR','en':'en_US','ja':'ja_JP'}[l])
            self.assertEqual(len(p.get('a',**{'aria-current':'page','data-language':l})),1)
    def test_all_ids_and_internal_links(self):
        for l,p in self.pages.items():
            self.assertEqual(p.ids(),self.pages['ko'].ids())
            for tag,a in p.tags:
                if tag in ('a','link','script','img'):
                    u=urlsplit(a.get('href',a.get('src','')))
                    if not u.netloc and u.path:self.assertTrue((build.DIST/u.path.lstrip('/')).exists(),(l,u.path))
                    if not u.netloc and u.fragment:self.assertIn(u.fragment,p.ids())
    def test_no_untranslated_visible_hangul(self):
        for l in ('en','ja'):
            p=self.pages[l]
            self.assertFalse(frontier.KOREAN.search(''.join(p.visible).replace('한국어','')))
            for _,a in p.tags:
                for k in ('aria-label','alt','placeholder','title','content','label'):
                    if a.get(k):self.assertFalse(frontier.KOREAN.search(a[k]),(l,k,a[k]))
    def test_records_same(self):
        for p in self.pages.values():
            for cl,n in [('project',50),('feature',12),('question-card',10),('atlas-card',10),('library-card',10)]:
                self.assertEqual(sum(cl in a.get('class','').split() for _,a in p.tags),n)
    def test_graph_identity_and_translation(self):
        g=json.loads((build.DIST/'graph.json').read_text())
        for l,s in self.html.items():
            local=json.loads(re.search(r'<script type="application/json" id="constellation-data">(.*?)</script>',s).group(1))
            self.assertEqual([{k:v for k,v in n.items() if k not in ('title','description')} for n in local['nodes']],[{k:v for k,v in n.items() if k not in ('title','description')} for n in g['nodes']])
            self.assertEqual([{k:v for k,v in e.items() if k!='rationale'} for e in local['relations']],[{k:v for k,v in e.items() if k!='rationale'} for e in g['relations']])
            if l!='ko':self.assertFalse(frontier.KOREAN.search(json.dumps(local,ensure_ascii=False)))
    def test_cross_language_indexes(self):
        for p in self.pages.values():
            a=p.get('article',id='project-ai_spacetime_lab')[0];self.assertIn('시공간',a['data-search']);self.assertIn('spacetime',a['data-search'].lower());self.assertIn('時空',a['data-search'])
            e=p.get('article',id='evidence-ev-ecosystem')[0];self.assertIn('Federated design',e['data-search']);self.assertIn('連合型設計',e['data-search'])
    def test_missing_translation_fails(self):
        with self.assertRaisesRegex(ValueError,'Missing en translation'):frontier.t('새로운 미번역 문장입니다.','en',self.m)
    def test_escaped_translation(self):
        p=frontier.Page('en',{'테스트':{'en':'<script>bad()</script>','ja':'テスト'}},{});p.feed('<p>테스트</p>');self.assertEqual(''.join(p.parts),'<p>&lt;script&gt;bad()&lt;/script&gt;</p>')
    def test_numeric_and_date_labels(self):
        self.assertEqual(frontier.t('72개 프로젝트','en',self.m),'72 projects')
        self.assertIn('2027-01-01',frontier.t('2027-01-01 기준 공개 목록. 운영 상태의 실시간 검증 결과가 아닙니다.','ja',self.m))
        self.assertIn('36',frontier.t('36개 열린 탐구 분야 · 하나의 프로젝트는 여러 분야에 속할 수 있습니다. 아래 연결은 HQ의 편집 관점이며 중복 집계됩니다.','en',self.m))
    def test_sitemap(self):
        root=ET.parse(build.DIST/'sitemap.xml').getroot();self.assertEqual(len(root),3)
        for u in root:self.assertEqual(len(u),5)
    def test_precache_and_recovery(self):
        s=(build.DIST/'sw.js').read_text();paths=json.loads(re.search(r'const PATHS = (\[.*\]);',s).group(1))
        self.assertTrue(set(frontier.LANGS.values())<=set(paths));self.assertNotIn('recovery.html',paths)
        self.assertTrue(all((build.DIST/x).is_file() for x in paths))
    def test_runtime_dictionary_complete(self):
        for l,s in self.html.items():
            d=json.loads(re.search(r'<script type="application/json" id="frontier-messages">(.*?)</script>',s).group(1))
            self.assertEqual(set(d),set(frontier.DYNAMIC))
            if l!='ko':self.assertTrue(all(not frontier.KOREAN.search(v) for v in d.values()))
    def test_future_approved_audit(self):
        for l in ('en','ja'):
            self.assertIn('2027',frontier.t('승인된 점검 기록 · 2027-01-01T00:00:00+00:00 · 50개 저장소',l,self.m))
            self.assertIn('ok 50',frontier.t('사이트 HEAD 응답: ok 50. 과거 관찰값이며 서비스 기능·가용성 보장 아님.',l,self.m))
if __name__=='__main__':unittest.main()
