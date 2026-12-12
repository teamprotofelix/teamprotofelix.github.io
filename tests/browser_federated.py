"""Real Chromium on a loopback origin; requires Playwright and built dist."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import json

ROOT=Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def exercise(browser,base):
    ctx=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce')
    page=ctx.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    paths=('index.html','index.en.html','index.ja.html')
    queries=('현대물리학·수학','Modern Physics & Mathematics','現代物理学・数学')
    for path in paths:
        page.goto(base+path)
        page.locator('#fed-controls').wait_for(state='visible')
        page.locator('#fed-type').select_option('project')
        for query in queries:
            page.locator('#fed-query').fill(query+' AI Spacetime Lab')
            card=page.locator('[data-record-id="project:AI_Spacetime_Lab"]')
            card.wait_for(state='visible')
            assert card.locator('.fed-context dt').count()==3
        page.locator('#fed-query').fill('no-such-record-942353')
        assert page.locator('#fed-empty').is_visible()
        page.locator('#fed-reset').click()
        assert not page.locator('#fed-empty').is_visible()
        page.locator('#constellation-node').select_option('domain:physics')
        page.locator('#fed-graph').click()
        count=page.locator('#fed-count')
        graph=page.locator('#constellation-node')
        def synced():
            assert count.get_attribute('data-graph-node')==graph.input_value()
        synced()
        page.locator('.constellation-neighbor button').first.click()
        assert graph.input_value()!='domain:physics'
        synced()
        page.locator('#constellation-home').click()
        assert graph.input_value()=='domain:intelligence'
        synced()
        page.locator('.cg-node:not(.cg-center) .cg-dot').first.click(force=True)
        assert graph.input_value()!='domain:intelligence'
        synced()
        page.locator('#fed-reset').click()
        page.locator('#fed-type').select_option('evolution')
        page.locator('#fed-query').fill('evo-symbolic-trace-experiment')
        assert page.locator('[data-record-id="evo-symbolic-trace-experiment"] [data-source-role="background"]').is_visible()
        page.locator('#fed-query').fill('evo-symbolic-trace-evidence')
        assert page.locator('[data-record-id="evo-symbolic-trace-evidence"] [data-source-role="documentary"]').is_visible()
        page.locator('#fed-reset').click()
        for width in (360,390,768,1024,1440,1920):
            page.set_viewport_size({'width':width,'height':900})
            for theme in ('light','dark','system'):
                page.locator('#theme').select_option(theme)
                assert page.evaluate('document.documentElement.scrollWidth')<=width,(path,width,theme)
        page.set_viewport_size({'width':1440,'height':900})
        print(path,'PASS: search, metadata, graph list/SVG/reset, source roles, 18 width/theme combinations')
    page.wait_for_function('navigator.serviceWorker.controller !== null')
    ctx.set_offline(True)
    for path in paths:
        page.goto(base+path)
        page.locator('#fed-type').select_option('project')
        page.locator('#fed-query').fill('AI Spacetime Lab')
        assert page.locator('[data-record-id="project:AI_Spacetime_Lab"]').is_visible()
    ctx.set_offline(False)
    assert not errors,errors
    ctx.close()
    nojs=browser.new_context(java_script_enabled=False)
    for path in paths:
        p=nojs.new_page();p.goto(base+path)
        assert p.locator('#project-ai_spacetime_lab').is_visible()
        assert p.locator('#research-explorer noscript').is_visible()
        p.close()
    nojs.close()
    print('PASS: all three locales offline with real service worker; static no-JS fallback.')

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT/'dist')))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            try:exercise(browser,'http://127.0.0.1:'+str(server.server_port)+'/')
            finally:browser.close()
    finally:
        server.shutdown();server.server_close();thread.join()
