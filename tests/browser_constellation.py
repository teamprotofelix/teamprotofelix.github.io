"""Optional Chromium memory-render test; no live HTTP or service-worker claims."""
import os, json, re, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];dist=ROOT/'dist'
html=(dist/'index.html').read_text()
html=re.sub(r'<link rel="stylesheet" href="(assets/[^" ]+)">',lambda m:'<style>'+(dist/m[1]).read_text()+'</style>',html)
html=re.sub(r'<script defer src="assets/[^" ]+"></script>','',html)
def inline(m):
 p=dist/m[1];mime={'.webp':'image/webp','.png':'image/png','.svg':'image/svg+xml'}[p.suffix];return 'src="data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()+'"'
html=re.sub(r'src="(assets/[^" ]+\.(?:webp|png|svg))"',inline,html)
graph=json.loads((dist/'graph.json').read_text())
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];p.on('pageerror',lambda err:errors.append(str(err)));p.set_content(html,wait_until='load')
 assert not p.locator('#constellation-interactive').is_visible();assert p.locator('.constellation-fallback-grid a').count()==len(graph['nodes'])
 for f in ('app.js','knowledge.js','constellation.js'):p.add_script_tag(content=(dist/'assets'/f).read_text())
 assert p.locator('#constellation-interactive').is_visible()
 for n in graph['nodes']:
  p.locator('#constellation-node').select_option(n['id'])
  for t in ('all','thematic','documented','proposed'):
   p.locator('#constellation-type').select_option(t);count=sum(n['id'] in (e['from'],e['to']) and (t=='all' or t==e['relation_type']) for e in graph['relations']);assert p.locator('.constellation-neighbor').count()==count,(n['id'],t);assert p.locator('#constellation-svg .cg-node').count()==count+1
 p.locator('#constellation-home').click();assert p.locator('#constellation-node').input_value()=='domain:intelligence';assert p.locator('#constellation-type').input_value()=='all'
 p.locator('.constellation-neighbor button').first.click();assert p.locator('#constellation-node').input_value()!='domain:intelligence';assert p.evaluate('document.activeElement.id')=='constellation-node'
 p.locator('#constellation-node').select_option('evidence:ev-peq');p.locator('#constellation-type').select_option('documented');assert p.locator('.constellation-neighbor').count()==2
 p.locator('#constellation-svg .cg-node:not(.cg-center)').first.click();assert p.locator('#constellation-node').input_value()!='evidence:ev-peq'
 p.locator('#constellation-node').select_option('project:peqrule');p.locator('#search').fill('nonexistentxyz');assert p.locator('#project-peqrule').is_hidden();p.locator('#constellation-anchor').click();assert p.locator('#project-peqrule').is_visible()
 p.locator('#constellation-home').click()
 for width in (360,390,768,1024,1440):
  p.set_viewport_size({'width':width,'height':900});box=p.locator('#constellation').bounding_box();assert box['width']<=width
  viewport=p.locator('.constellation-viewport').bounding_box();assert viewport['width']<=box['width']+1
 assert not errors,errors;b.close()
 print('PASS: 320 node/type combinations, navigation, keyboard-focus restoration, SVG selection, linked-card reset, static fallback and graph viewport sizing.')
