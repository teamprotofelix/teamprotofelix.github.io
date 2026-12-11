"""Render built public HTML/resources in Chromium memory; no origin or real SW checks."""
import os,json,re,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];dist=ROOT/'dist'
html=(dist/'index.html').read_text().replace('<link rel="stylesheet" href="assets/style.css">','<style>'+(dist/'assets/style.css').read_text()+'</style>')
html=re.sub(r'<script defer src="assets/(?:app|pwa)\.js"></script>','',html)
def inline(m):
 f=dist/m.group(1);mime={'.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml'}[f.suffix];return 'src="data:'+mime+';base64,'+base64.b64encode(f.read_bytes()).decode()+'"'
html=re.sub(r'src="(assets/[^" ]+\.(?:png|webp|svg))"',inline,html)
cat=json.loads((dist/'catalog.json').read_text());ds=json.loads((dist/'domains.json').read_text());qs=json.loads((dist/'questions.json').read_text())
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900},color_scheme='dark',reduced_motion='reduce');errors=[];p.on('pageerror',lambda err:errors.append(str(err)));p.set_content(html,wait_until='load')
 assert p.locator('.project:visible').count()==50 and p.locator('.question-card:visible').count()==10
 p.add_script_tag(content=(dist/'assets/app.js').read_text());p.add_script_tag(content=(dist/'assets/pwa.js').read_text())
 for sel,values,key in [('#research-domain',[x['id'] for x in ds['domains']],'domains'),('#research-method',[x['id'] for x in ds['methods']],'methods'),('#research-stage',ds['stages'],'stage')]:
  for value in values:
   p.locator(sel).select_option(value);expected=sum(value==x[key] if key=='stage' else value in x[key] for x in cat['projects']);assert p.locator('.project:visible').count()==expected,(sel,value);assert p.locator('#empty').is_visible()==(expected==0);assert p.locator('#results').inner_text().startswith(f'{expected} /')
  p.locator('#reset').click()
 for item in cat['categories']:
  p.locator(f'[data-filter="{item["id"]}"]').click();assert p.locator('.project:visible').count()==sum(x['category']==item['id'] for x in cat['projects'])
 p.locator('#reset').click();p.locator('[data-filter="ip"]').click();p.locator('#research-domain').select_option('intelligence');p.locator('#research-method').select_option('reasoning');p.locator('#research-stage').select_option('PROTOTYPE');p.locator('#search').fill('PEQ');assert p.locator('.project:visible').count()==1
 p.locator('#search').fill('NO-SUCH-PROJECT-zz');assert p.locator('#empty').is_visible();p.locator('#reset').click()
 for item in ds['domains']:
  v=item['id'];p.locator(f'[data-question-domain="{v}"]').click();assert p.locator('.question-card:visible').count()==sum(v in q['domain_ids'] for q in qs['questions'])
 p.locator('#question-domain').select_option('all');p.locator('[data-atlas="physics"]').click();assert p.locator('#research-domain').input_value()=='physics';p.locator('[data-show-project="eqai"]').first.click();assert p.locator('.project:visible').count()==50
 for w in (360,390,768,1024,1440):
  p.set_viewport_size({'width':w,'height':900})
  for theme in ('light','dark'):
   p.locator('#theme').select_option(theme);assert p.locator('html').get_attribute('data-theme')==theme;assert p.evaluate('document.body.scrollWidth')<=w,(w,theme,p.evaluate('document.body.scrollWidth'))
 p.locator('#theme').select_option('dark');p.add_style_tag(content='.top{position:static}');p.set_viewport_size({'width':1440,'height':900});p.locator('#atlas').screenshot(path=str(ROOT/'preview-atlas.png'));p.locator('#questions .question-card').first.screenshot(path=str(ROOT/'preview-question.png'));p.locator('#pwa').screenshot(path=str(ROOT/'preview-pwa.png'));p.set_viewport_size({'width':390,'height':844});p.locator('#atlas').screenshot(path=str(ROOT/'preview-atlas-mobile.png'))
 # The real OS installation dialog is not invoked; simulate supported event to validate the UI.
 p.evaluate('''() => {const ev=new Event('beforeinstallprompt',{cancelable:true});ev.prompt=async()=>{window.promptCalled=true};ev.userChoice=Promise.resolve({outcome:'dismissed'});window.dispatchEvent(ev)}''');assert p.locator('#pwa-install').is_visible();p.locator('#pwa-install').click();assert p.evaluate('window.promptCalled') and not p.locator('#pwa-install').is_visible()
 assert not errors,errors;b.close()
 print('PASS memory Chromium: static JS-off markup, 40 individual filters (10 domains, 7 methods, 6 stages, 7 categories, 10 question domains), intersection, empty/reset, related link, 10 viewport/theme combinations, simulated install prompt.')
