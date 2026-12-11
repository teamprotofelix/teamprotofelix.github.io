"""Optional Chromium memory QA with actual built CSS and images (no real origin or SW).
Run python tools/build.py first, then CHROMIUM_PATH=/path/to/chromium python tests/browser_frontier.py.
Set FRONTIER_PREVIEW_DIR for optional screenshots, outside the repository.
"""
import base64,os,re,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];dist=ROOT/'dist'
langs={'ko':'index.html','en':'index.en.html','ja':'index.ja.html'}
preview=os.environ.get('FRONTIER_PREVIEW_DIR')
if preview:Path(preview).mkdir(parents=True,exist_ok=True)
def prepare(path):
    h=(dist/path).read_text()
    h=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+(dist/m[1]).read_text()+'</style>',h)
    scripts=re.findall(r'<script defer src="([^"]+)"></script>',h)
    h=re.sub(r'<script defer src="[^"]+"></script>','',h)
    def inline(m):
        p=dist/m[1];mime={'.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml'}[p.suffix];return 'src="data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()+'"'
    return re.sub(r'src="(assets/[^" ]+\.(?:png|webp|svg))"',inline,h),scripts

def contrast(a,b):
    def luminance(v):
        rgb=[int(v[i:i+2],16)/255 for i in (1,3,5)];rgb=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb];return sum(v*w for v,w in zip(rgb,(.2126,.7152,.0722)))
    x,y=sorted((luminance(a),luminance(b)));return (y+.05)/(x+.05)

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
    for lang,path in langs.items():
        p=b.new_page(viewport={'width':1440,'height':900},color_scheme='dark',reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        html,scripts=prepare(path);p.set_content(html,wait_until='load')
        # Static, accessible navigation and complete catalog before any scripts.
        assert p.locator('#hq-nav').is_visible();assert p.locator('.project:visible').count()==50;assert p.locator('.question-card:visible').count()==10;assert p.locator('.library-card:visible').count()==10
        assert p.locator('[data-language]').count()==3;assert p.locator('html').get_attribute('lang')==lang
        p.set_viewport_size({'width':360,'height':850});assert p.locator('#hq-nav').is_visible();assert p.evaluate('document.body.scrollWidth')<=360,(lang,'no-js',p.evaluate('document.body.scrollWidth'))
        for src in scripts:p.add_script_tag(content=(dist/src).read_text())
        assert p.locator('#constellation-interactive').is_visible()
        # Cross-language project and evidence queries on every page.
        for query in ('시공간·상대론·인과 구조','spacetime, relativity and causal structures','時空・相対論・因果構造'):
            p.locator('#search').fill(query);assert p.locator('#project-ai_spacetime_lab').is_visible(),(lang,query);assert p.locator('.project:visible').count()==1,(lang,query,p.locator('.project:visible').count())
        p.locator('#reset').click();assert p.locator('.project:visible').count()==50
        for query in ('독립 서비스의 연합형 설계','Federated design of independent services','独立サービスの連合型設計'):
            p.locator('#library-search').fill(query);assert p.locator('#evidence-ev-ecosystem').is_visible();assert p.locator('.library-card:visible').count()==1
        p.locator('#library-reset').click();assert p.locator('.library-card:visible').count()==10
        p.locator('#question-domain').select_option('physics');assert p.locator('#question-causal-universe').is_visible();p.locator('#question-domain').select_option('all')
        p.locator('#constellation-node').select_option('evidence:ev-ecosystem');p.locator('#constellation-type').select_option('documented');assert p.locator('.constellation-neighbor').count()>=2
        if lang!='ko':assert not re.search('[가-힣]',p.locator('#constellation-status').inner_text()+p.locator('#constellation-description').inner_text()+p.locator('#constellation-neighbors').inner_text()+p.locator('#results').inner_text()+p.locator('#question-results').inner_text()+p.locator('#library-results').inner_text()+p.locator('#pwa-state').inner_text()),lang
        assert p.locator('.cg-center .cg-halo').evaluate('(el)=>getComputedStyle(el).animationName')=='none'
        # Keyboard-operated mobile menu and escape focus return.
        p.locator('#frontier-menu').focus();p.keyboard.press('Enter');assert p.locator('#hq-nav').is_visible();assert p.locator('#frontier-menu').get_attribute('aria-expanded')=='true';p.keyboard.press('Escape');assert not p.locator('#hq-nav').is_visible();assert p.locator('#frontier-menu').evaluate('(el)=>el===document.activeElement')
        p.evaluate("location.hash='#atlas'");p.wait_for_function("document.querySelector('[data-language=ja]').getAttribute('href').endsWith('#atlas')")
        for width in (360,390,768,1440):
            p.set_viewport_size({'width':width,'height':900})
            for theme in ('light','dark'):
                p.locator('#theme').select_option(theme);assert p.evaluate('document.body.scrollWidth')<=width,(lang,width,theme,p.evaluate('document.body.scrollWidth'))
                css=p.evaluate("(()=>{const s=getComputedStyle(document.documentElement);return [s.getPropertyValue('--accent').trim(),s.getPropertyValue('--surface').trim(),s.getPropertyValue('--muted').trim(),s.getPropertyValue('--bg').trim()]})()")
                css=[v if len(v)==7 else '#'+''.join(c*2 for c in v[1:]) for v in css]
                assert contrast(css[0],css[1])>=4.5 and contrast(css[2],css[3])>=4.5,(lang,theme,css)
        if preview:
            p.locator('#theme').select_option('dark');p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(Path(preview)/f'frontier-{lang}-desktop.png'))
            p.set_viewport_size({'width':390,'height':844});p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(Path(preview)/f'frontier-{lang}-mobile.png'))
        assert not errors,errors;p.close();print(lang,'PASS')
    b.close()
print('PASS: three locale static pages; 24 viewport/theme combinations; 18 cross-language search queries; mobile keyboard navigation; shared anchor; localized graph, status and PWA UI; reduced motion and selected theme token contrast.')
