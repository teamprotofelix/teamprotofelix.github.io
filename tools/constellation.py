"""Deterministic public knowledge graph, built entirely from reviewed metadata."""
import json, re
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
TYPES=('thematic','documented','proposed')
LABELS={'thematic':'주제상 연결','documented':'등록 문서 근거','proposed':'탐구 제안'}
def e(x):return escape(str(x),quote=True)
def need(ok,msg):
    if not ok:raise ValueError(msg)
def node_id(kind,key):return kind+':'+key

def nodes(c,d,q,ev):
    out=[]
    def add(kind,key,title,desc,anchor,status=''):
        out.append(dict(id=node_id(kind,key),kind=kind,title=title,description=desc,anchor=anchor,status=status))
    for x in d['domains']:add('domain',x['id'],x['title'],x['description'],'#atlas')
    for x in c['projects']:add('project',x['repo'],x['title'],x['summary'],'#project-'+x['repo'].lower(),x['stage'])
    for x in q['questions']:add('question',x['id'],x['title'],x['question'],'#question-'+x['id'],x['stage'])
    for k,x in ev.items():add('evidence',k,k.upper(),x['result_summary'],'#evidence-'+k,'DOCUMENT')
    return out

def edge(a,b,typ,why,ref=None):
    a,b=sorted((a,b));return {'from':a,'to':b,'relation_type':typ,'rationale':why,'evidence_ref':ref}
def derived(c,d,q,ev):
    out=[]
    for p in c['projects']:
        for v in p['domains']:out.append(edge(node_id('domain',v),node_id('project',p['repo']),'thematic','공개 카탈로그의 편집 연구 분야 태그'))
    for x in q['questions']:
        for v in x['domain_ids']:out.append(edge(node_id('domain',v),node_id('question',x['id']),'thematic','탐구 질문의 편집 연구 분야'))
        for v in x['project_ids']:out.append(edge(node_id('question',x['id']),node_id('project',v),'thematic','탐구 질문에 등록된 주제상 관련 프로젝트'))
    for k,x in ev.items():
        for v in x['project_ids']:out.append(edge(node_id('evidence',k),node_id('project',v),'documented','고정 커밋 README에 등록된 문서 근거; 실측 아님',k))
        for v in x['question_ids']:out.append(edge(node_id('evidence',k),node_id('question',v),'documented','질문에 연결된 문서 근거; 가설 검증 아님',k))
    return sorted(out,key=lambda x:(x['from'],x['to'],x['relation_type']))
def read():return json.loads((ROOT/'data/relations.json').read_text(encoding='utf-8'))
def regenerate(c,d,q,ev):
    old=read();need(set(old)=={'schema_version','relations'} and old['schema_version']==1,'relation schema')
    new={'schema_version':1,'relations':derived(c,d,q,ev)+[x for x in old['relations'] if x.get('relation_type')=='proposed']}
    validate(c,d,q,ev,new)
    (ROOT/'data/relations.json').write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def validate(c,d,q,ev,data=None):
    data=read() if data is None else data
    need(set(data)=={'schema_version','relations'} and type(data['schema_version']) is int and data['schema_version']==1 and isinstance(data['relations'],list),'relation schema')
    ns=nodes(c,d,q,ev);ids={x['id']:x for x in ns};seen=set(); actual=[]
    for x in data['relations']:
        need(isinstance(x,dict) and set(x)=={'from','to','relation_type','rationale','evidence_ref'},'relation fields')
        a,b,t=x['from'],x['to'],x['relation_type'];need(a in ids and b in ids and a<b and t in TYPES,'invalid relation endpoints/type')
        need((a,b) not in seen,'duplicate relation');seen.add((a,b));need(isinstance(x['rationale'],str) and 0<len(x['rationale'].strip())<=500,'rationale')
        need(ids[a]['status']!='UNKNOWN' and ids[b]['status']!='UNKNOWN','unknown project must remain isolated')
        if t=='proposed':need(a.startswith('domain:') and b.startswith('domain:') and x['evidence_ref'] is None,'proposal must link two domains without evidence')
        else:actual.append(x)
    need(sorted(actual,key=lambda x:(x['from'],x['to'],x['relation_type']))==derived(c,d,q,ev),'derived relationships diverge; regenerate with --update-catalog')
    return {'schema_version':1,'nodes':ns,'relations':data['relations']}
def markdown(g):
    by={x['id']:x for x in g['nodes']};lines=['# Knowledge Constellation','','공개 카탈로그·탐구 질문·문서 근거에서 생성한 지식 관계 지도. 실제 API 연동, 과학적 인과관계 또는 검증된 성과가 아니다.','',f'노드 {len(by)}개 · 관계 {len(g["relations"])}개. UNKNOWN 프로젝트는 관계를 부여하지 않는다.','']
    for t in TYPES:
        lines += [f'## {LABELS[t]} · {t}','','| 연결 A | 연결 B | 이유 | 근거 ID |','| --- | --- | --- | --- |']
        for x in g['relations']:
            if x['relation_type']==t:lines.append(f'| {by[x["from"]]["title"].replace("|","/")} | {by[x["to"]]["title"].replace("|","/")} | {x["rationale"].replace("|","/")} | {x["evidence_ref"] or "—"} |')
        lines.append('')
    return '\n'.join(lines)+'\n'
def render(g):
    kinds={'domain':'연구 분야','project':'프로젝트','question':'탐구 질문','evidence':'문서 근거'}
    opts=''.join(f'<optgroup label="{label}">'+''.join(f'<option value="{e(n["id"])}">{e(n["title"])}</option>' for n in g['nodes'] if n['kind']==k)+'</optgroup>' for k,label in kinds.items())
    fallback=''.join(f'<h3>{label}</h3><ul>'+''.join(f'<li><a href="{e(n["anchor"])}">{e(n["title"])}</a></li>' for n in g['nodes'] if n['kind']==k)+'</ul>' for k,label in kinds.items())
    t=(ROOT/'site/constellation.template.html').read_text(encoding='utf-8')
    payload=json.dumps(g,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    for k,v in {'NODE_COUNT':len(g['nodes']),'EDGE_COUNT':len(g['relations']),'NODE_OPTIONS':opts,'FALLBACK':fallback,'GRAPH_DATA':payload}.items():t=t.replace('@@'+k+'@@',str(v))
    return t

def audit_render(c):
    import check_public
    a=check_public.validate(json.loads((ROOT/'data/link_snapshot.json').read_text(encoding='utf-8')),c)
    if a['checked_at'] is None:return '<p class="note">링크·README 점검: 아직 승인된 점검 기록이 없습니다. 현재 운영 상태를 확인한 것이 아닙니다.</p>'
    counts={s:sum(x['website_status']==s for x in a['rows']) for s in sorted(check_public.STATUSES)}
    rows=''.join(f'<tr><td>{e(x["repo"])}</td><td>{e(x["repository_status"])}</td><td>{e(x["website_status"])}</td><td>{e(x["change"])}</td></tr>' for x in a['rows'])
    return f'<details class="constellation-fallback"><summary>승인된 점검 기록 · {e(a["checked_at"])} · {len(a["rows"])}개 저장소</summary><p>사이트 HEAD 응답: {e(", ".join(f"{k} {v}" for k,v in counts.items() if v))}. 과거 관찰값이며 서비스 기능·가용성 보장 아님.</p><div class="audit-scroll"><table><thead><tr><th>저장소</th><th>README 조회</th><th>웹사이트</th><th>변경 제안</th></tr></thead><tbody>{rows}</tbody></table></div></details>'
