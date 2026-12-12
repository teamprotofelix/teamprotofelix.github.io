"""Build the public HQ website from a reviewed, offline catalog. Python 3.10+ only."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import csv, json, shutil, re, io, hashlib
import research, knowledge, constellation, check_public, frontier, observatory, federated
ROOT=Path(__file__).resolve().parents[1]; SITE=ROOT/'site'; DIST=ROOT/'dist'; OWNER='teamprotofelix'; BASE='https://github.com/teamprotofelix/teamprotofelix.github.io/blob/main/'
def e(x):return escape(str(x),quote=True)
def load():
    d=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf-8')); cats=d['categories']; ps=d['projects']
    assert re.fullmatch(r'\d+\.\d+\.\d+',d['version']) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',d['snapshot'])
    assert d['version']==(ROOT/'VERSION').read_text().strip(), 'Version mismatch'
    ids={c['id'] for c in cats}; assert len(ids)==len(cats) and ids
    for c in cats:
        assert re.fullmatch(r'[a-z]+',c['id']) and all(c[k].strip() for k in ['title','en','description'])
        assert (SITE/'assets'/f"{c['id']}.webp").is_file()
    seen=set()
    for p in ps:
        n=p['repo']; assert re.fullmatch(r'[A-Za-z0-9_.-]+',n) and n not in ('.','..') and n.casefold() not in seen;seen.add(n.casefold())
        assert p['category'] in ids and p['title'].strip() and p['summary'].strip() and type(p['featured']) is bool
        assert p['github']==f'https://github.com/{OWNER}/{n}'
        assert p['source'] in {'readme','readme+cname','listing','new'}
        if p['source']=='listing':assert not p['website'] and not p['featured'] and p['category']=='other'
        if p['website']:
            u=urlsplit(p['website']);assert u.scheme=='https' and u.hostname and not u.username and not u.password and not u.fragment
        assert isinstance(p['website'],(str,type(None)))
    rd,rq=research.load(d); _,ev=knowledge.load(d,rd,rq)
    constellation.validate(d,rd,rq,ev)
    observatory.load(d,rq,ev)
    check_public.validate(json.loads((ROOT/'data/link_snapshot.json').read_text(encoding='utf-8')),d)
    return d

def link(p):
    w=f'<a href="{e(p["website"])}" target="_blank" rel="noopener noreferrer">웹사이트 ↗</a>' if p['website'] else ''
    return f'<div class="links">{w}<a href="{e(p["github"])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a></div>'

def resources():
    return [
        ('01 / VISION','비전과 운영 원칙','범학문적 연구·창작팀의 정체성과 책임 있는 탐구.','docs/VISION.md'),
        ('02 / CHARTER','팀 헌장 초안','탐구의 목적, 인간의 책임, 독립성과 공개 원칙.','docs/CHARTER.md'),
        ('03 / METHOD','TPF Inquiry Loop','질문에서 검증과 성찰, 공유로 이어지는 방법론.','docs/RESEARCH_METHOD.md'),
        ('04 / PLAN','전체 구현 계획','Research Atlas, Question Lab 및 후속 단계의 설계.','docs/IMPLEMENTATION_PLAN.md'),
        ('05 / ARCHITECTURE','프로젝트 구조','HQ, MOIP Gateway, EQAI Ecosystem의 역할과 경계.','docs/ARCHITECTURE.md'),
        ('06 / OPERATIONS','운영·배포 매뉴얼','GitHub Pages, Actions, 브랜치 보호, 도메인 전환.','docs/OPERATIONS.md'),
        ('07 / ROADMAP','발전 로드맵','버전별 목표, 지식 축적과 연구 탐색 계획.','docs/ROADMAP.md'),
        ('08 / DATA','공개 프로젝트 카탈로그','편집 가능한 JSON 및 문서형 카탈로그.','resources/PROJECTS.md'),
        ('09 / RESEARCH','연구 지도 및 질문 인덱스','다중 분야 분류, 질문과 관련 프로젝트.','resources/RESEARCH_INDEX.md'),
        ('10 / PWA','앱 설치 및 오프라인','설치 방법, 캐시 범위 및 업데이트 정책.','docs/PWA.md'),
        ('11 / DOWNLOAD','CSV 다운로드','공개 저장소의 이름, 분류, 소개, 확인된 링크.','catalog.csv'),
        ('12 / EVIDENCE','공개 문서 근거','출처와 한계가 기록된 자료 인덱스.','resources/KNOWLEDGE_INDEX.md'),
        ('14 / GRAPH','지식 관계 인덱스','주제·문서·제안 관계의 전체 기록.','resources/RELATIONS_INDEX.md'),
        ('13 / POLICY','지식 공개 및 검토','공개 승인·근거 수준·연구 기록 기준.','docs/KNOWLEDGE_POLICY.md'),
        ('15 / GLOBAL','번역 및 국제 접근성','언어 전환, 검색, 원문 보존 및 접근성 정책.','docs/GLOBAL_FRONTIER.md'),
    ]

def render(d):
    rd,rq=research.load(d); kr,ev=knowledge.load(d,rd,rq)
    cats=d['categories'];ps=d['projects']; by={x['id']:x for x in cats}
    counts={c['id']:sum(p['category']==c['id'] for p in ps) for c in cats}
    domains=''.join(f'<a class="domain-card" href="#catalog" data-domain="{e(c["id"])}"><img loading="lazy" src="assets/{e(c["id"])}.webp" alt="" width="1600" height="900"><div class="domain-content"><div class="domain-line"><strong>{e(c["title"])}</strong><span class="count">{counts[c["id"]]:02}</span></div><small>{e(c["en"])}</small><p>{e(c["description"])}</p></div></a>' for c in cats)
    featured=''.join(f'<article class="feature"><div class="feature-art"><img src="assets/{e(p["category"])}.webp" alt="" width="1600" height="900" loading="lazy"><span>{e(by[p["category"]]["en"])}</span></div><div class="feature-body"><h3>{e(p["title"])}</h3><p>{e(p["summary"])}</p>{link(p)}</div></article>' for p in ps if p['featured'])
    directory=''.join(f'<article class="project" id="{e(research.project_id(p["repo"]))}" data-category="{e(p["category"])}" data-research="{e(" ".join(p["domains"]))}" data-methods="{e(" ".join(p["methods"]))}" data-stage="{e(p["stage"])}"><span class="tag">{e(by[p["category"]]["title"])}</span><h3>{e(p["title"])}</h3><div class="repo">{e(p["repo"])}</div><p>{e(p["summary"])}</p>{research.labels(p,rd)}{knowledge.links(p["evidence_refs"],ev)}{link(p)}</article>' for p in ps)
    filters='<button type="button" data-filter="all" aria-pressed="true">전체 '+str(len(ps))+'</button>'+''.join(f'<button type="button" data-filter="{e(c["id"])}" aria-pressed="false">{e(c["title"])} {counts[c["id"]]}</button>' for c in cats)
    res=''.join(f'<a class="resource" href="{e(BASE+path if path.endswith(".md") else path)}"'+(' target="_blank" rel="noopener noreferrer"' if path.endswith('.md') else ' download')+f'><small>{e(k)}</small><h3>{e(title)}</h3><p>{e(desc)}</p><span>자료 열기 ↗</span></a>' for k,title,desc,path in resources())
    replacements={'COUNT':len(ps),'DOMAINS':len(cats),'LINKS':sum(bool(p['website']) and p['source']!='new' for p in ps),'VERSION':d['version'],'SNAPSHOT':d['snapshot'],'DOMAIN_CARDS':domains,'FEATURED':featured,'FILTERS':filters,'DIRECTORY':directory,'RESOURCES':res,'LIBRARY':knowledge.render(d,rd,rq,kr,ev)}
    replacements.update(research.render(d,rd,rq))
    replacements['CONSTELLATION']=constellation.render(constellation.validate(d,rd,rq,ev))
    replacements['AUDIT']=constellation.audit_render(d)
    html=(SITE/'index.template.html').read_text(encoding='utf-8')
    for k,v in replacements.items():html=html.replace('@@'+k+'@@',str(v))
    assert not re.search(r'@@[A-Z_]+@@',html)
    return html

def markdown(d):
    lines=['# 공개 프로젝트 카탈로그','',f'공개 저장소 스냅샷: **{d["snapshot"]}** · 총 **{len(d["projects"])}개**.','', '분류와 요약은 HQ의 편집 관점입니다. 원본 README 및 CNAME은 각 저장소에서 확인할 수 있습니다. `listing`은 상세 소개 미확인, `new`는 이번 HQ 신규 기획입니다. 링크는 실시간 운영 상태가 아닙니다.','']
    rd,_=research.load(d); dn={x['id']:x['title'] for x in rd['domains']}; mn={x['id']:x['title'] for x in rd['methods']}
    for c in d['categories']:
        lines += [f'## {c["title"]} · {c["en"]}','','| 저장소 | 소개 | 웹사이트 | 근거 | 연구 분야 | 방법 | 상태 | 문서 근거 ID |','| --- | --- | --- | --- | --- | --- | --- | --- |']
        for p in d['projects']:
            if p['category']!=c['id']:continue
            website=f'[웹사이트]({p["website"]})' if p['website'] else '—'
            lines.append(f'| [{p["repo"]}]({p["github"]}) | {p["summary"].replace("|","/")} | {website} | {p["source"]} | {", ".join(dn[v] for v in p["domains"]) or "—"} | {", ".join(mn[v] for v in p["methods"]) or "—"} | {p["stage"]} | {", ".join(p["evidence_refs"]) or "—"} |')
        lines.append('')
    lines += ['문서 근거 ID의 원본·한계는 [KNOWLEDGE_INDEX](KNOWLEDGE_INDEX.md) 참조. 실측 증거가 아니다.','']
    return '\n'.join(lines)+'\n'

def indexes(d):
    rd,rq=research.load(d);kr,ev=knowledge.load(d,rd,rq)
    return {'PROJECTS.md':markdown(d),'RESEARCH_INDEX.md':research.markdown(d,rd,rq),'KNOWLEDGE_INDEX.md':knowledge.markdown(d,rd,rq,kr,ev),'RELATIONS_INDEX.md':constellation.markdown(constellation.validate(d,rd,rq,ev))}

def build():
    d=load(); html=render(d); expected=indexes(d)
    for name,content in expected.items():
        assert (ROOT/'resources'/name).read_text(encoding='utf-8')==content, 'Regenerate '+name+' with --update-catalog'
    for _,_,_,p in resources():
        if p.endswith('.md'):assert (ROOT/p).is_file(),p
    if DIST.exists():shutil.rmtree(DIST)
    DIST.mkdir();shutil.copytree(SITE/'assets',DIST/'assets')
    translations=frontier.load()
    rd,rq=research.load(d)
    _,ev=knowledge.load(d,rd,rq)
    evolution=observatory.load(d,rq,ev)
    shutil.copyfile(ROOT/'data/evolution.json',DIST/'assets/evolution.json')
    search=frontier.search_indexes(d,rd,knowledge.read('resources.json'),knowledge.read('evidence.json'),translations)
    graph=constellation.validate(d,rd,rq,ev)
    for lang,path in frontier.LANGS.items():
        page=observatory.render_page(frontier.render(html,lang,translations,search),lang,evolution,ev)
        (DIST/path).write_text(federated.render_page(page,lang,d,graph,evolution,ev,resources(),translations,rd,rq,knowledge.read('resources.json')),encoding='utf-8')
    shutil.copyfile(SITE/'404.html',DIST/'404.html')
    (DIST/'.nojekyll').touch();(DIST/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://teamprotofelix.github.io/sitemap.xml\n');(DIST/'sitemap.xml').write_text(frontier.sitemap(),encoding='utf-8')
    for name in ('catalog.json','domains.json','questions.json','resources.json','evidence.json'): shutil.copyfile(ROOT/'data'/name,DIST/name)
    rd,rq=research.load(d); _,ev=knowledge.load(d,rd,rq)
    (DIST/'graph.json').write_text(json.dumps(constellation.validate(d,rd,rq,ev),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    shutil.copyfile(ROOT/'data/link_snapshot.json',DIST/'link_snapshot.json')
    shutil.copyfile(SITE/'manifest.webmanifest',DIST/'manifest.webmanifest')
    shutil.copyfile(SITE/'recovery.html',DIST/'recovery.html')
    shutil.copyfile(SITE/'recovery.js',DIST/'recovery.js')
    with (DIST/'catalog.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['repo','category','title','summary','website','github','source','domains','methods','stage','evidence_refs','source_refs','reviewed_at'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,list) else v for k,v in p.items()} for p in d['projects'])
    make_worker()
    print(f'Build OK: {len(d["projects"])} repositories; {sum(p["featured"] for p in d["projects"])} featured; {len(list(DIST.rglob("*.webp")))} WebP assets')

def make_worker():
    # Recovery page is intentionally never cached. Only reviewed public artifacts are cached.
    paths=[*frontier.LANGS.values(),'manifest.webmanifest','catalog.json','catalog.csv','domains.json','questions.json','resources.json','evidence.json','graph.json','link_snapshot.json']+sorted(p.relative_to(DIST).as_posix() for p in (DIST/'assets').rglob('*') if p.is_file())
    template=(SITE/'sw.template.js').read_text(encoding='utf-8')
    h=hashlib.sha256(template.encode())
    for path in paths:
        h.update(path.encode()+b'\0'+hashlib.sha256((DIST/path).read_bytes()).digest())
    (DIST/'sw.js').write_text(template.replace('@@CACHE_REVISION@@',json.dumps(h.hexdigest()[:24])).replace('@@PRECACHE@@',json.dumps(paths)),encoding='utf-8')

if __name__=='__main__':
    import sys
    if '--update-catalog' in sys.argv:
        d=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf-8')); rd,rq=research.load(d); _,ev=knowledge.load(d,rd,rq)
        constellation.regenerate(d,rd,rq,ev)
        for name,content in indexes(load()).items():(ROOT/'resources'/name).write_text(content,encoding='utf-8')
    build()
