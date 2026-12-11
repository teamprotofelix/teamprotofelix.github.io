"""Public-only knowledge registry. Documentary evidence is not a measured result."""
import json, re
from pathlib import Path
from datetime import date
from html import escape
ROOT=Path(__file__).resolve().parents[1]
RESOURCE_KEYS=set('id title type summary path_or_url source revision published_at checked_at visibility review_status project_ids domain_ids limitations'.split())
EVIDENCE_KEYS=set('id kind resource_id source_url source_commit source_blob checked_at method result_summary limitations visibility review_status project_ids question_ids'.split())
def e(v):return escape(str(v),quote=True)
def read(name):return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))
def sha(s):return isinstance(s,str) and bool(re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})',s))
def require(ok,msg):
    if not ok:raise ValueError(msg)
def ident(v):return isinstance(v,str) and bool(re.fullmatch(r'[a-z][a-z0-9-]*',v))
def strings(x,ks):
    for k in ks:require(isinstance(x[k],str) and bool(x[k].strip()) and len(x[k])<=4000,k)
def refs(v,allowed,name,nonempty=True):
    require(isinstance(v,list) and all(isinstance(x,str) for x in v),name)
    require((bool(v) or not nonempty) and len(v)==len(set(v)) and set(v)<=allowed,name)
def day(v):
    require(isinstance(v,str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',v)),'date');date.fromisoformat(v)
def registry(data,key,keys):
    require(set(data)=={'schema_version',key} and type(data['schema_version']) is int and data['schema_version']==1 and isinstance(data[key],list),key)
    out={}
    for x in data[key]:
        require(isinstance(x,dict) and set(x)==keys,'registry fields')
        require(ident(x['id']) and x['id'] not in out,'duplicate/invalid id')
        # Fail closed: draft/private/unreviewed entries must never reach dist or public git.
        require(x['visibility']=='public' and x['review_status']=='approved','only approved public records allowed')
        out[x['id']]=x
    return out

def load(catalog,domains,questions,resources=None,evidence=None):
    r=registry(read('resources.json') if resources is None else resources,'resources',RESOURCE_KEYS)
    ev=registry(read('evidence.json') if evidence is None else evidence,'evidence',EVIDENCE_KEYS)
    ps={x['repo']:x for x in catalog['projects']}; qs={x['id']:x for x in questions['questions']}; ds={x['id'] for x in domains['domains']}
    known={k for k,p in ps.items() if p['source']!='listing' and p['stage']!='UNKNOWN'}
    for rid,x in r.items():
        strings(x,['title','summary','source','limitations']);day(x['checked_at']);
        if x['published_at'] is not None:day(x['published_at'])
        refs(x['project_ids'],known,'resource project');refs(x['domain_ids'],ds,'resource domain')
        require(x['type']=='PROJECT_DOCUMENT' and x['source']=='project README','unsupported resource type')
        require(sha(x['revision']) and len(x['project_ids'])==1,'pinned resource revision')
        require(x['path_or_url']==ps[x['project_ids'][0]]['github']+'/blob/'+x['revision']+'/README.md','invalid pinned source URL')
        require(set(x['domain_ids'])<=set(ps[x['project_ids'][0]]['domains']),'resource domain mismatch')
    for eid,x in ev.items():
        require(x['kind']=='DOCUMENT','only documentary records are supported in v0.4.0')
        strings(x,['method','result_summary','limitations']);day(x['checked_at']);require(sha(x['source_blob']),'source blob hash')
        require(x['resource_id'] in r,'missing resource');src=r[x['resource_id']]
        require((x['source_url'],x['source_commit'],x['project_ids'],x['checked_at'])==(src['path_or_url'],src['revision'],src['project_ids'],src['checked_at']),'source mismatch')
        refs(x['project_ids'],known,'evidence projects');refs(x['question_ids'],set(qs),'evidence questions')
        for qid in x['question_ids']:
            q=qs[qid];require(set(x['project_ids'])<=set(q['project_ids']) and bool(set(src['domain_ids'])&set(q['domain_ids'])),'unrelated evidence')
    for name,p in ps.items():
        expected={eid for eid,x in ev.items() if name in x['project_ids']};refs(p['evidence_refs'],set(ev),'project evidence',False);require(set(p['evidence_refs'])==expected,'project backlink mismatch')
        require(p['stage']!='MEASURED','documentary evidence cannot support MEASURED')
    for qid,q in qs.items():
        expected={eid for eid,x in ev.items() if qid in x['question_ids']};refs(q['evidence_refs'],set(ev),'question evidence',False);require(set(q['evidence_refs'])==expected,'question backlink mismatch')
    require(set(r)=={x['resource_id'] for x in ev.values()},'unlinked resources')
    return r,ev

def links(refs_, ev):
    if not refs_:return '<p class="evidence-note">연결된 근거 자료 없음.</p>'
    return '<div class="evidence-note"><strong>문서 근거 · 실측 아님</strong><div class="question-links">'+''.join(f'<a href="#evidence-{e(i)}" data-library-target="{e(i)}">{e(i)} ↗</a>' for i in refs_)+'</div></div>'
def render(catalog,domains,questions,r,ev):
    dn={x['id']:x['title'] for x in domains['domains']}; qs={x['id']:x['title'] for x in questions['questions']}; ps={x['repo']:x['title'] for x in catalog['projects']}
    cards=[]
    for eid,x in ev.items():
        s=r[x['resource_id']]; tags=''.join(f'<span class="research-chip">{e(dn[v])}</span>' for v in s['domain_ids'])
        qlinks=''.join(f'<a href="#question-{e(v)}" data-library-question="{e(v)}">{e(qs[v])} →</a>' for v in x['question_ids'])
        plinks=''.join(f'<a href="#project-{e(v.lower())}" data-show-project="{e(v)}">{e(ps[v])} →</a>' for v in x['project_ids'])
        cards.append(f'<article class="library-card" id="evidence-{e(eid)}" data-library-domains="{e(" ".join(s["domain_ids"]))}"><div class="question-meta"><span>{e(eid.upper())} / DOCUMENT</span><span class="research-stage">문서 근거</span></div><h3>{e(s["title"])}</h3><div class="research-tags">{tags}</div><p>{e(x["result_summary"])}</p><div class="library-limit"><strong>근거의 한계</strong><p>{e(x["limitations"])}</p></div><details><summary>출처와 검토 기록</summary><dl><dt>원본</dt><dd>{e(s["project_ids"][0])} / README.md</dd><dt>커밋</dt><dd><code>{e(x["source_commit"])}</code></dd><dt>Git blob</dt><dd><code>{e(x["source_blob"])}</code></dd><dt>확인일 · 방법</dt><dd>{e(x["checked_at"])} · {e(x["method"])}</dd></dl></details><div class="question-links">{qlinks}{plinks}</div><div class="links"><a href="{e(x["source_url"])}" target="_blank" rel="noopener noreferrer">고정 원본 읽기 ↗</a></div></article>')
    opts='<option value="all">전체 분야</option>'+''.join(f'<option value="{e(i)}">{e(t)}</option>' for i,t in dn.items())
    template=(ROOT/'site/knowledge.template.html').read_text(encoding='utf-8')
    for k,v in {'CARDS':''.join(cards),'OPTIONS':opts,'COUNT':len(ev),'QUESTION_COVERAGE':sum(bool(q['evidence_refs']) for q in questions['questions'])}.items():template=template.replace('@@'+k+'@@',str(v))
    require(not re.search(r'@@[A-Z_]+@@',template),'knowledge template tokens')
    return template

def markdown(catalog,domains,questions,r,ev):
    q={x['id']:x['title'] for x in questions['questions']};out=['# Knowledge Commons & Evidence','','문서에 명시된 범위의 기록이다. 검증된 연구 성과가 아니며 MEASURED는 등록하지 않았다. 공개 원본의 고정 커밋과 Git blob을 추적한다. `checked_at`은 문서 확인일이며 공개일·서비스 테스트일이 아니다.','',f'공개 자료 {len(r)}개 · 문서 근거 {len(ev)}개 · 질문 연결 {sum(bool(x["evidence_refs"]) for x in questions["questions"])}개.','']
    for eid,x in ev.items():
        s=r[x['resource_id']];out += [f'## {eid} · {s["title"]}','',x['result_summary'],'',f'- 질문: {", ".join(q[i] for i in x["question_ids"])}',f'- 프로젝트: {", ".join(x["project_ids"])}',f'- 원본: [{s["project_ids"][0]} / README.md]({x["source_url"]})',f'- 커밋: `{x["source_commit"]}` · Git blob: `{x["source_blob"]}`',f'- 확인: {x["checked_at"]} · {x["method"]}',f'- 한계: {x["limitations"]}','']
    return '\n'.join(out)+'\n'
