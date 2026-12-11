"""Validated editorial research metadata; never fetches external repositories."""
import json, re
from pathlib import Path
from html import escape
from datetime import date
import knowledge
ROOT=Path(__file__).resolve().parents[1]
def e(v):return escape(str(v),quote=True)
def read(name):return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))
def ids(values, allowed):
    assert isinstance(values,list) and all(isinstance(v,str) for v in values)
    assert len(values)==len(set(values)) and set(values)<=allowed, values

def load(catalog, domains=None, questions=None):
    d=read('domains.json') if domains is None else domains
    q=read('questions.json') if questions is None else questions
    for group in ('domains','methods'):
        entries=d[group]; seen=set()
        for x in entries:
            assert re.fullmatch(r'[a-z][a-z0-9-]*',x['id']) and x['id'] not in seen
            seen.add(x['id']); assert x['title'].strip()
            if group=='domains': assert all(x[k].strip() for k in ('en','description','symbol')) and type(x['sort_order']) is int
        assert seen
    assert len(set(x['sort_order'] for x in d['domains']))==len(d['domains'])
    assert d['stages']==['VISION','CONCEPT','PROTOTYPE','MEASURED','NARRATIVE','UNKNOWN']
    ds={x['id'] for x in d['domains']}; ms={x['id'] for x in d['methods']}; stages=set(d['stages']); ps={p['repo']:p for p in catalog['projects']}
    date.fromisoformat(catalog['research_reviewed_at']); date.fromisoformat(q['editorial_date'])
    for p in ps.values():
        ids(p['domains'],ds);ids(p['methods'],ms);assert p['stage'] in stages
        # The current registry contains documentary evidence, never measured outcomes.
        assert p['stage']!='MEASURED'
        if p['source']=='listing':
            assert p['stage']=='UNKNOWN' and not p['domains'] and not p['methods'] and not p['source_refs'] and not p['evidence_refs'] and p['reviewed_at'] is None
        else:
            assert p['domains'] and p['methods'] and p['stage']!='UNKNOWN'
            assert p['source_refs']==[p['github']];date.fromisoformat(p['reviewed_at'])
    seen=set()
    for item in q['questions']:
        assert re.fullmatch(r'[a-z][a-z0-9-]*',item['id']) and item['id'] not in seen;seen.add(item['id'])
        assert all(isinstance(item[k],str) and item[k].strip() for k in ('title','question','approach','limitations'))
        ids(item['domain_ids'],ds);ids(item['project_ids'],set(ps));assert item['domain_ids'] and item['project_ids']
        assert item['stage']=='CONCEPT'
        for n in item['project_ids']:assert ps[n]['stage']!='UNKNOWN' and set(ps[n]['domains'])&set(item['domain_ids']), (item['id'],n)
    knowledge.load(catalog,d,q)
    return d,q

def project_id(name):return 'project-'+name.lower()
def options(entries):return '<option value="all">전체</option>'+''.join(f'<option value="{e(i)}">{e(t)}</option>' for i,t in entries)
def labels(p,d):
    names={x['id']:x['title'] for x in d['domains']};methods={x['id']:x['title'] for x in d['methods']}
    tags=''.join(f'<span class="research-chip">{e(names[v])}</span>' for v in p['domains'])
    return f'<div class="research-tags">{tags}<span class="research-stage">{e(p["stage"])}</span></div><p class="research-methods">{e(" · ".join(methods[v] for v in p["methods"]) or "연구 분류 미확인")}</p>'
def render(catalog,d,q):
    ps=catalog['projects']; by={p['repo']:p for p in ps}; dn={x['id']:x['title'] for x in d['domains']}; _,ev=knowledge.load(catalog,d,q)
    atlas=''.join(f'<article class="atlas-card"><div class="atlas-heading"><span class="atlas-symbol" aria-hidden="true">{e(x["symbol"])}</span><span class="atlas-count">{sum(x["id"] in p["domains"] for p in ps)} PROJECTS</span></div><h3>{e(x["title"])}</h3><small lang="en">{e(x["en"])}</small><p>{e(x["description"])}</p><div class="atlas-links"><a href="#catalog" data-atlas="{e(x["id"])}">프로젝트 탐색 →</a><a href="#questions" data-question-domain="{e(x["id"])}">질문 보기 →</a></div></article>' for x in sorted(d['domains'],key=lambda x:x['sort_order']))
    questions=''
    for n,item in enumerate(q['questions'],1):
        related=''.join(f'<a href="#{e(project_id(p))}" data-show-project="{e(p)}">{e(by[p]["title"])}</a>' for p in item['project_ids'])
        tags=''.join(f'<span class="research-chip">{e(dn[v])}</span>' for v in item['domain_ids'])
        questions+=f'<article class="question-card" id="question-{e(item["id"])}" data-question-domains="{e(" ".join(item["domain_ids"]))}"><div class="question-meta"><span>Q{n:02d} / {e(item["title"])}</span><span class="research-stage">CONCEPT</span></div><h3>{e(item["question"])}</h3><div class="research-tags">{tags}</div><dl><dt>탐구 방법 제안</dt><dd>{e(item["approach"])}</dd><dt>한계 · 검증 상태</dt><dd>{e(item["limitations"])}</dd></dl>{knowledge.links(item["evidence_refs"],ev)}<p class="related-label">주제상 관련 프로젝트</p><div class="question-links">{related}</div></article>'
    dopts=options((x['id'],x['title']) for x in d['domains'])
    return {'ATLAS':atlas,'QUESTIONS':questions,'RESEARCH_COUNT':len(d['domains']),'QUESTION_COUNT':len(q['questions']),'DOMAIN_OPTIONS':dopts,'METHOD_OPTIONS':options((x['id'],x['title']) for x in d['methods']),'STAGE_OPTIONS':options((v,v) for v in d['stages'])}
def markdown(catalog,d,q):
    dn={x['id']:x['title'] for x in d['domains']}; by={p['repo']:p for p in catalog['projects']}; _,ev=knowledge.load(catalog,d,q)
    out=['# Research Atlas & Question Lab','','HQ 편집 분류 및 질문 초안 · '+q['editorial_date']+'. 원본 카탈로그 스냅샷은 '+catalog['snapshot']+'.','다중 태그는 중복 집계된다. 상태는 연구 관점의 편집 분류이며 실시간 가용성, 공식 권한, 측정 성과를 뜻하지 않는다. [문서 근거 레지스트리](KNOWLEDGE_INDEX.md)는 실측 증거가 아니다.','','## 연구 분야','']
    for x in d['domains']:
        out += [f'### {x["title"]} · {x["en"]}',x['description'],'',', '.join(f'[{p["repo"]}]({p["github"]})' for p in catalog['projects'] if x['id'] in p['domains']),'']
    out+=['## 탐구 질문','']
    for x in q['questions']:
        sources=', '.join(f'[{i}]({ev[i]["source_url"]})' for i in x['evidence_refs']) or '없음'
        out += [f'### {x["title"]} · CONCEPT',x['question'],'',f'- 분야: {", ".join(dn[v] for v in x["domain_ids"])}',f'- 방법 제안: {x["approach"]}',f'- 한계: {x["limitations"]}',f'- 문서 근거(실측 아님): {sources}','- 관련 프로젝트: '+', '.join(f'[{p}]({by[p]["github"]})' for p in x['project_ids']),'']
    return '\n'.join(out)+'\n'
