"""Optional in-memory browser test; not a real HTTP/PWA lifecycle test."""
from pathlib import Path
import os,re,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
html=(D/'index.html').read_text(encoding='utf-8')
html=re.sub(r'<script\s+defer\s+src="assets/[^\"]+"></script>','',html)
html=re.sub(r'<link rel="stylesheet" href="assets/([^\"]+)"\s*>',lambda m:'<style>'+(D/'assets'/m[1]).read_text()+'</style>',html)
# No external assets or navigation are needed for this DOM behavior test.
html=re.sub(r'(<img\b[^>]*?)\s+src="[^\"]+"',r'\1',html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda err:errors.append(str(err)));page.set_content(html,wait_until='domcontentloaded')
 assert page.locator('.library-card').count()==10 and page.locator('.project').count()==50
 page.add_script_tag(content=(D/'assets/app.js').read_text());page.add_script_tag(content=(D/'assets/knowledge.js').read_text());page.add_script_tag(content=(D/'assets/pwa.js').read_text())
 visible=lambda sel:page.locator(sel+':not([hidden])').count()
 assert visible('.library-card')==10
 ev=json.loads((D/'evidence.json').read_text())['evidence'];rs={x['id']:x for x in json.loads((D/'resources.json').read_text())['resources']}
 for d in json.loads((D/'domains.json').read_text())['domains']:
  val=d['id'];page.locator('#library-domain').select_option(val);assert visible('.library-card')==sum(val in rs[x['resource_id']]['domain_ids'] for x in ev)
 page.locator('#library-domain').select_option('all');page.locator('#library-search').fill('LOGOS');assert visible('.library-card')==1
 page.locator('#library-domain').select_option('finance');assert visible('.library-card')==0;assert page.locator('#library-empty').get_attribute('hidden') is None
 page.locator('[data-library-target="ev-logos"]').first.evaluate('(a)=>a.click()');assert visible('.library-card')==10 and page.locator('#library-domain').input_value()=='all'
 page.locator('#research-stage').select_option('UNKNOWN');assert visible('.project')==5;page.locator('#evidence-logos [data-show-project]').evaluate('(a)=>a.click()');assert visible('.project')==50
 page.locator('#question-domain').select_option('finance');assert visible('.question-card')<10;page.locator('#evidence-logos [data-library-question]').evaluate('(a)=>a.click()');assert visible('.question-card')==10
 page.locator('#library-search').fill('not-a-match-xyz');assert visible('.library-card')==0;page.locator('#library-reset').evaluate('(a)=>a.click()');assert visible('.library-card')==10
 assert not errors,errors;b.close()
 print('PASS: knowledge domain/search intersection, empty/reset, evidence links, project/question filter reset, existing static catalog.')
