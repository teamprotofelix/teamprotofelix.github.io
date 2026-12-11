from pathlib import Path
from playwright.sync_api import sync_playwright
import re,base64
r=Path(__file__).resolve().parents[1];dist=r/'dist';html=(dist/'index.html').read_text().replace('<link rel="stylesheet" href="assets/style.css">','<style>'+(dist/'assets/style.css').read_text()+'</style>').replace('<script defer src="assets/app.js"></script>','')
def inline(m):
 p=dist/m.group(1);return 'src="data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()+'"'
html=re.sub(r'src="(assets/[^" ]+\.(?:webp|svg))"',inline,html)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
 for width in (360,390,768,1024,1440):
  for theme in ('light','dark'):
   p=b.new_page(viewport={'width':width,'height':900},color_scheme=theme);p.set_content(html,wait_until='load');assert p.locator('#mission').is_visible();assert p.locator('#method li').count()==6;assert p.locator('.horizon-list li').count()==10;assert p.locator('.project:visible').count()==50;assert p.locator('body').evaluate('(el)=>el.scrollWidth')<=width,(width,theme,p.locator('body').evaluate('(el)=>el.scrollWidth'))
   # Keyboard-only skip link and focus order.
   p.keyboard.press('Tab');assert p.evaluate('document.activeElement.className')=='skip';p.keyboard.press('Enter');assert p.evaluate('document.activeElement.id')=='main';assert p.evaluate('location.hash')=='#main'
   p.locator('a[href="#method"]').first.focus();p.keyboard.press('Enter');assert p.evaluate('location.hash')=='#method';assert p.locator('#method').is_visible()
   p.add_script_tag(content=(dist/'assets/app.js').read_text());p.locator('#theme').select_option(theme);assert p.locator('html').get_attribute('data-theme')==theme
   p.close()
 b.close()
print('10 viewport/theme combinations PASS: 360/390/768/1024/1440 × light/dark; new sections, static content, no horizontal overflow, keyboard focus/activation, theme selector.')
