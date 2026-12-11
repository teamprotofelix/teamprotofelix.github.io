import copy,json,re,sys,unittest
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import observatory as o

class ObservatoryTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'data/evolution.json').read_text(encoding='utf-8'))
        # Self-contained fixtures exercise validation, independent of external data.
        self.c={'projects':[{'repo':t['project']} for t in self.data['tracks']]}
        self.q={'questions':[{'id':t['question'],'project_ids':[t['project']]} for t in self.data['tracks']]}
        self.ev={t['evidence']:{'kind':'DOCUMENT','visibility':'public','review_status':'approved','checked_at':'2026-12-11','project_ids':[t['project']],'question_ids':[t['question']],'source_url':'https://github.com/example/example/blob/'+'a'*40+'/README.md'} for t in self.data['tracks']}
    def valid(self):return o.load(self.c,self.q,self.ev,self.data)
    def test_seed(self):self.assertEqual(len(self.valid()['tracks']),3)
    def test_dangling_reference(self):
        self.data['tracks'][0]['question']='missing';self.assertRaises(ValueError,self.valid)
    def test_unrelated_reference(self):
        self.data['tracks'][0]['evidence']=self.data['tracks'][1]['evidence'];self.assertRaises(ValueError,self.valid)
    def test_duplicate(self):
        self.data['events'][0]['id']=self.data['tracks'][0]['id'];self.assertRaises(ValueError,self.valid)
    def test_future(self):
        self.data['tracks'][0]['recorded_at']='2026-12-12';self.assertRaises(ValueError,self.valid)
    def test_invalid_calendar_date(self):
        self.data['as_of']='2026-02-30';self.assertRaises(ValueError,self.valid)
    def test_no_measured(self):
        self.data['tracks'][0]['stages'][2]['status']='measured';self.assertRaises(ValueError,self.valid)
    def test_wrong_phase(self):
        self.data['tracks'][0]['stages'].reverse();self.assertRaises(ValueError,self.valid)
    def test_private(self):
        self.data['tracks'][0]['visibility']='private';self.assertRaises(ValueError,self.valid)
    def test_unreviewed_event(self):
        self.data['events'][0]['review_status']='draft';self.assertRaises(ValueError,self.valid)
    def test_missing_translation(self):
        del self.data['tracks'][0]['title']['ja'];self.assertRaises(ValueError,self.valid)
    def test_untranslated(self):
        self.data['tracks'][0]['title']['en']='한글';self.assertRaises(ValueError,self.valid)
    def test_source_allowlist(self):
        self.data['events'][0]['source_path']='../../private';self.assertRaises(ValueError,self.valid)
    def test_later_source(self):
        self.ev[self.data['tracks'][0]['evidence']]['checked_at']='2026-12-12';self.assertRaises(ValueError,self.valid)
    def test_render_three_locales(self):
        base='<html><head></head><body><nav></nav><main></main></body></html>'
        class P(HTMLParser):
            def __init__(self,s):super().__init__();self.ids=[];self.visible=[];self.feed(s)
            def handle_starttag(self,t,a):
                a=dict(a)
                if 'id' in a:self.ids.append(a['id'])
            def handle_data(self,s):self.visible.append(s)
        ids=[]
        for lang in o.LANGS:
            html=o.render_page(base,lang,self.valid(),self.ev);p=P(html);ids.append(p.ids)
            self.assertEqual(len(p.ids),len(set(p.ids)));self.assertEqual(html.count('data-evo-status='),20)
            self.assertIn('href="#evolution"',html);self.assertIn('assets/evolution.json',html)
            if lang!='ko':self.assertIsNone(re.search('[\uac00-\ud7a3]',''.join(p.visible)))
        self.assertEqual(ids[0],ids[1]);self.assertEqual(ids[1],ids[2])
    def test_escape(self):
        self.data['tracks'][0]['title']['en']='<script>alert(1)</script>'
        html=o.render_page('<head></head><nav></nav><main></main>','en',self.valid(),self.ev)
        self.assertNotIn('<script>alert(1)</script>',html);self.assertIn('&lt;script&gt;',html)
    def test_missing_integration_anchor(self):
        self.assertRaises(ValueError,o.render_page,'<head></head><main></main>','en',self.valid(),self.ev)

if __name__=='__main__':unittest.main()
