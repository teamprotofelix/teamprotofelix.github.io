"""Deterministic static localization of the HQ. No network or machine translation at build time."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import json, re
ROOT=Path(__file__).resolve().parents[1]
LANGS={'ko':'index.html','en':'index.en.html','ja':'index.ja.html'}
URL='https://teamprotofelix.github.io/'
KOREAN=re.compile('[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]')
DYNAMIC=['개 프로젝트','개 질문','개 문서 근거','직접 연결 {n}개','주제상 연결','등록 문서 근거','탐구 제안','연구 분야','프로젝트','탐구 질문','문서 근거','상세 미확인 프로젝트: 관계를 부여하지 않았습니다.','선택한 유형의 관계가 없습니다.','오프라인 · 저장된 HQ 자료만 이용할 수 있습니다.','새 버전이 준비되었습니다. 새 버전 적용 버튼을 눌러 주세요.','앱 모드 · 외부 서비스는 인터넷 연결이 필요합니다.','HQ 오프라인 준비 완료 · 외부 서비스 제외','온라인 · 오프라인 저장은 브라우저 지원 및 최초 준비 완료 후 가능합니다.','인터넷 연결 후 업데이트를 확인하세요.','새 버전 확인 중…','새 버전 준비 중 · 완료 후 적용 버튼이 나타납니다.','업데이트 확인 요청 완료 · 새 버전이 발견되면 안내합니다.','업데이트 확인 실패 · 연결 상태를 확인한 뒤 다시 시도하세요.','오프라인 준비 실패 · 일반 웹사이트로 이용할 수 있습니다.']

def load():
    data=json.loads((ROOT/'data/translations.json').read_text(encoding='utf-8'))
    if set(data)!={'schema_version','messages'} or type(data['schema_version']) is not int or data['schema_version']!=1 or not isinstance(data['messages'],dict):raise ValueError('translation schema')
    for k,v in data['messages'].items():
        if not k.strip() or not isinstance(v,dict) or set(v)!={'en','ja'} or any(not isinstance(x,str) or not x.strip() for x in v.values()):raise ValueError('invalid translation: '+k)
    if set(DYNAMIC)-set(data['messages']):raise ValueError('missing runtime messages')
    return data['messages']

def t(s,lang,m):
    if lang=='ko':return s
    if s in m:return m[s][lang]
    if not KOREAN.search(s):return s
    # Data-dependent labels have stable IDs but changing counts/dates.
    match=re.fullmatch(r'(\d+)개(.*)',s)
    if match:
        n,tail=match.groups();key='{n}개'+tail
        if key in m:return m[key][lang].replace('{n}',n)
        if '개'+tail in m:return n+m['개'+tail][lang]
    match=re.fullmatch(r'(\d{4}-\d\d-\d\d)(.*)',s)
    if match:
        date,tail=match.groups();key='{date}'+tail
        if key in m:return m[key][lang].replace('{date}',date)
    match=re.fullmatch(r'(Q\d+ / )(.+)',s)
    if match:return match[1]+t(match[2],lang,m)
    match=re.fullmatch(r'(.+?) (\d+)',s)
    if match:return t(match[1],lang,m)+' '+match[2]
    match=re.fullmatch(r'(.+?) ([→↗↓])',s)
    if match:return t(match[1],lang,m)+' '+match[2]
    if ' · ' in s:return ' · '.join(t(x,lang,m) for x in s.split(' · '))
    if s.startswith('사이트 HEAD 응답: ') and '. 과거 관찰값이며 서비스 기능·가용성 보장 아님.' in s:
        return s.replace('사이트 HEAD 응답',t('사이트 HEAD 응답',lang,m)).replace('과거 관찰값이며 서비스 기능·가용성 보장 아님.',t('과거 관찰값이며 서비스 기능·가용성 보장 아님.',lang,m))
    raise ValueError('Missing '+lang+' translation: '+s)

def json_script(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def esc(x):return escape(str(x),quote=True)

def search_indexes(c,domains,resources,evidence,m):
    dn={x['id']:x for x in domains['domains']}; mn={x['id']:x for x in domains['methods']}; cats={x['id']:x for x in c['categories']};res={x['id']:x for x in resources['resources']}
    def multi(strings):return ' '.join(dict.fromkeys(t(s,l,m) for s in strings for l in LANGS if s))
    out={}
    for p in c['projects']:
        texts=[p['repo'],p['title'],p['summary'],cats[p['category']]['title'],p['stage']]+[dn[x]['title'] for x in p['domains']]+[mn[x]['title'] for x in p['methods']]
        out['project-'+p['repo'].lower()]=multi(texts)
    for x in evidence['evidence']:
        s=res[x['resource_id']];out['evidence-'+x['id']]=multi([x['id'],s['title'],x['result_summary'],x['limitations'],*x['project_ids'],*[dn[v]['title'] for v in s['domain_ids']]])
    return out

class Page(HTMLParser):
    def __init__(self,lang,m,search):
        super().__init__(convert_charrefs=True);self.lang=lang;self.m=m;self.search=search;self.parts=[];self.script=None;self.style=False
    def handle_decl(self,d):self.parts.append('<!'+d+'>')
    def handle_comment(self,s):self.parts.append('<!--'+s+'-->')
    def handle_starttag(self,tag,attrs):self.start(tag,attrs,'>')
    def handle_startendtag(self,tag,attrs):self.start(tag,attrs,'/>')
    def start(self,tag,attrs,end):
        a=dict(attrs);lang=self.lang;m=self.m
        if tag=='script':self.script=a.get('id','script')
        if tag=='style':self.style=True
        if tag=='html':a['lang']=lang
        if tag=='meta' and a.get('property')=='og:url':a['content']=URL+('' if lang=='ko' else LANGS[lang])
        if tag=='meta' and a.get('property')=='og:description' and lang!='en':a['content']='TeamProtoFelix — AI와 코딩으로 분야를 초월해 인간 지성의 경계를 탐구하는 범학문적 연구·창작팀.'
        if tag=='link' and a.get('rel')=='canonical':a['href']=URL+('' if lang=='ko' else LANGS[lang])
        if a.get('id') in self.search:a['data-search']=self.search[a['id']]
        # Existing original-language links remain original; label their scope with a tooltip.
        if tag=='a' and (a.get('href','').startswith('https://github.com/') or a.get('download') is not None or 'download' in a):
            if '/blob/' in a.get('href','') or '/tree/' in a.get('href','') or 'download' in a:a['title']='공개 원본의 언어는 저장소마다 다릅니다. HQ 번역은 편집 요약의 번역이며 원문·JSON·CSV·Markdown은 원래 언어를 유지합니다.'
        for k in ('aria-label','alt','placeholder','content','label','title'):
            if k in a and a[k] is not None:a[k]=t(a[k],lang,m)
        self.parts.append('<'+tag+''.join(' '+k if v is None else ' '+k+'="'+esc(v)+'"' for k,v in a.items())+end)
    def handle_endtag(self,tag):
        if tag=='script':self.script=None
        if tag=='style':self.style=False
        self.parts.append('</'+tag+'>')
    def handle_data(self,s):
        if self.script:
            if self.script=='constellation-data' and self.lang!='ko':
                g=json.loads(s)
                for n in g['nodes']:
                    for k in ('title','description'):n[k]=t(n[k],self.lang,self.m)
                for x in g['relations']:x['rationale']=t(x['rationale'],self.lang,self.m)
                s=json_script(g)
            self.parts.append(s);return
        if self.style:self.parts.append(s);return
        stripped=s.strip()
        if stripped:
            self.parts.append(escape(s[:len(s)-len(s.lstrip())]+t(stripped,self.lang,self.m)+s[len(s.rstrip()):],quote=False))
        else:self.parts.append(s)

def render(html,lang,m,search):
    langs=''.join(f'<a class="language-link" href="{path}" hreflang="{l}" lang="{l}" data-language="{l}"'+(' aria-current="page"' if l==lang else '')+f'>{label}</a>' for (l,path),label in zip(LANGS.items(),('한국어','English','日本語')))
    # Language names are native endonyms, not translatable interface strings.
    nav='<div class="language-switch" role="group" aria-label="언어 선택">'+langs+'</div><button id="frontier-menu" type="button" aria-expanded="false" aria-controls="hq-nav" hidden>메뉴</button>'
    html=html.replace('<nav aria-label="주 메뉴">','<nav id="hq-nav" aria-label="주 메뉴">',1).replace('<div class="nav-end">','<div class="nav-end">'+nav,1)
    note='<p class="wrap locale-note">공개 원본의 언어는 저장소마다 다릅니다. HQ 번역은 편집 요약의 번역이며 원문·JSON·CSV·Markdown은 원래 언어를 유지합니다.</p>'
    html=html.replace('<div class="library" id="library" aria-labelledby="library-title">','<div class="library" id="library" aria-labelledby="library-title">'+note.replace('wrap locale-note','locale-note'),1).replace('</main>',note+'</main>',1)
    if lang!='ko':html=html.replace('href="recovery.html">앱 복구','href="recovery.html">원문 복구 안내 (한국어)')
    html=html.replace('<script defer src="assets/app.js"></script>','<script defer src="assets/frontier.js"></script><script defer src="assets/app.js"></script>',1)
    html=html.replace('</head>','<link rel="stylesheet" href="assets/frontier.css">'+''.join(f'<link rel="alternate" hreflang="{l}" href="{URL+ ("" if l=="ko" else p)}">' for l,p in LANGS.items())+f'<link rel="alternate" hreflang="x-default" href="{URL}"><meta property="og:locale" content="'+{'ko':'ko_KR','en':'en_US','ja':'ja_JP'}[lang]+'"></head>',1)
    html=html.replace('</body>','<script type="application/json" id="frontier-messages">'+json_script({k:t(k,lang,m) for k in DYNAMIC})+'</script></body>',1)
    # Parse generated HTML to translate only visible text/metadata, never IDs, URLs, or program source.
    # Native language labels remain as written.
    local=dict(m,한국어={'en':'한국어','ja':'한국어'})
    p=Page(lang,local,search);p.feed(html);p.close();return ''.join(p.parts)


def sitemap():
    links={l:URL+('' if l=='ko' else p) for l,p in LANGS.items()}
    alternate=''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l,u in links.items())+f'<xhtml:link rel="alternate" hreflang="x-default" href="{URL}"/>'
    return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(f'<url><loc>{u}</loc>{alternate}</url>' for u in links.values())+'</urlset>'
