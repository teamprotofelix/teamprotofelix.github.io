"""Optional real Chromium HTTP/service-worker QA. Install Playwright; set CHROMIUM_PATH if needed."""
import os, json, re, tempfile, shutil, threading, hashlib
from functools import partial
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
def main():
 with tempfile.TemporaryDirectory() as tmp:
  web=Path(tmp)/'dist';shutil.copytree(ROOT/'dist',web)
  (web/'other-project').mkdir();(web/'other-project/index.html').write_text('OTHER PROJECT')
  http=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(web)))
  threading.Thread(target=http.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{http.server_port}/'
  try:
   with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--no-proxy-server'])
    c=b.new_context(viewport={'width':1440,'height':900},color_scheme='dark');p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url,wait_until='load');p.wait_for_function('!!navigator.serviceWorker.controller',timeout=20000)
    assert p.locator('.project:visible').count()==50
    cat=json.loads((web/'catalog.json').read_text());ds=json.loads((web/'domains.json').read_text());qs=json.loads((web/'questions.json').read_text())
    for sel,values,key in [('#research-domain',[x['id'] for x in ds['domains']],'domains'),('#research-method',[x['id'] for x in ds['methods']],'methods'),('#research-stage',ds['stages'],'stage')]:
     for value in values:
      p.locator(sel).select_option(value);expected=sum(value==x[key] if key=='stage' else value in x[key] for x in cat['projects']);assert p.locator('.project:visible').count()==expected,(sel,value);assert p.locator('#empty').is_visible()==(expected==0);assert p.locator('#results').inner_text().startswith(f'{expected} /')
     p.locator('#reset').click()
    for item in cat['categories']:
     p.locator(f'[data-filter="{item["id"]}"]').click();assert p.locator('.project:visible').count()==sum(x['category']==item['id'] for x in cat['projects'])
    p.locator('#reset').click();p.locator('[data-filter="ip"]').click();p.locator('#research-domain').select_option('intelligence');p.locator('#research-method').select_option('reasoning');p.locator('#research-stage').select_option('PROTOTYPE');p.locator('#search').fill('PEQ');assert p.locator('.project:visible').count()==1;assert 'PEQ Rule Engine' in p.locator('.project:visible').inner_text()
    p.locator('#search').fill('NO-SUCH-PROJECT-zz');assert p.locator('#empty').is_visible();p.locator('#reset').click()
    for item in ds['domains']:
     v=item['id'];p.locator(f'[data-question-domain="{v}"]').click();assert p.locator('.question-card:visible').count()==sum(v in q['domain_ids'] for q in qs['questions'])
    p.locator('#question-domain').select_option('all');p.locator('[data-atlas="physics"]').click();assert p.locator('#research-domain').input_value()=='physics';p.locator('[data-show-project="eqai"]').first.click();assert p.locator('.project:visible').count()==50;assert p.locator('#project-eqai').is_visible();p.locator('#theme').select_option('light');p.reload();assert p.locator('html').get_attribute('data-theme')=='light';p.locator('#theme').select_option('dark')
    for w in (360,390,768,1024,1440):
     p.set_viewport_size({'width':w,'height':900})
     for theme in ('light','dark'):
      p.locator('#theme').select_option(theme);assert p.evaluate('document.body.scrollWidth')<=w,(w,theme,p.evaluate('document.body.scrollWidth'))
    p.locator('#theme').select_option('dark');p.set_viewport_size({'width':1440,'height':900});p.locator('#atlas').screenshot(path=str(ROOT/'preview-atlas.png'));p.locator('#questions .question-card').first.screenshot(path=str(ROOT/'preview-question.png'));p.locator('#pwa').screenshot(path=str(ROOT/'preview-pwa.png'));p.set_viewport_size({'width':390,'height':844});p.locator('#atlas').screenshot(path=str(ROOT/'preview-atlas-mobile.png'))
    # Browser-level installability diagnostics when CDP supports it (does not install OS app).
    cdp=c.new_cdp_session(p)
    try:print('Installability errors:',cdp.send('Page.getInstallabilityErrors'))
    except Exception as exc:print('CDP installability diagnostics unavailable',exc)
    assert p.evaluate("fetch('other-project/').then(r=>r.text())")=='OTHER PROJECT'
    p.evaluate("caches.open('other-project-cache').then(c=>c.put('/other-sentinel',new Response('other')))")
    c.set_offline(True);p.reload(wait_until='load');assert p.locator('.project:visible').count()==50;assert p.locator('.question-card:visible').count()==10;assert p.locator('#pwa-state').inner_text().startswith('오프라인');p.locator('#research-stage').select_option('UNKNOWN');assert p.locator('.project:visible').count()==5
    assert p.evaluate("fetch('catalog.json').then(r=>r.json()).then(d=>d.projects.length)")==50
    assert p.evaluate("fetch('other-project/').then(()=>false,()=>true)")
    c.set_offline(False);p.locator('#reset').click()
    # Stage a second coherent snapshot, require explicit activation, then verify cache isolation.
    old=p.evaluate("caches.keys().then(a=>a.filter(k=>k.startsWith('tpf-hq:')))")
    assert len(old)==1
    f=web/'index.html';f.write_text(f.read_text().replace('</title>',' UPDATED</title>'))
    sw=web/'sw.js';sw.write_text(re.sub(r'const CACHE = PREFIX \+ "[0-9a-f]{24}";', 'const CACHE = PREFIX + "'+hashlib.sha256(f.read_bytes()).hexdigest()[:24]+'";',sw.read_text()))
    p.evaluate('navigator.serviceWorker.getRegistration().then(r=>r.update())');p.wait_for_function('navigator.serviceWorker.getRegistration().then(r=>!!r.waiting)',timeout=20000);assert 'UPDATED' not in p.title();expect(p.locator('#pwa-update')).to_be_visible(timeout=10000);p.locator('#pwa-update').click();p.wait_for_function("document.title.includes('UPDATED')",timeout=20000)
    p.wait_for_function("caches.keys().then(a=>a.filter(k=>k.startsWith('tpf-hq:')).length===1 && a.includes('other-project-cache'))");assert p.evaluate('caches.keys()')!=old;assert not errors,errors
    nojs=b.new_context(java_script_enabled=False);page=nojs.new_page();page.goto(url);assert page.locator('.project').count()==50;assert page.locator('.question-card').count()==10;nojs.close();c.close();b.close()
    print('PASS real HTTP: all category/domain/method/stage/question filters, intersection, empty, reset, links, theme persistence, 10 viewport/theme combinations, no-JS, service worker first install, offline, unrelated route/cache isolation, explicit update and reload.')
  finally:http.shutdown();http.server_close()
if __name__=='__main__':main()
