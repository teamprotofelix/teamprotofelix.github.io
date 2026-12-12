"""Localized, deterministic federation of reviewed HQ records."""
from html import escape
from html.parser import HTMLParser
import frontier, observatory

LANGS=tuple(frontier.LANGS)
KINDS=('project','domain','question','evidence','relation','evolution','document')
FEDERATION=('teamprotofelix.github.io','MOIP_Gateway','EQAI_Ecosystem','eqai','protofelix','Logos_Symbolic_AI','AI_Spacetime_Lab','Creative_LAB','caipex','Utility')
BASE='https://github.com/teamprotofelix/teamprotofelix.github.io/blob/main/'
LABELS={
 'overview':('연구 본부 현황','Research Headquarters Overview','研究本部の概要'),
 'explorer':('통합 연구 탐색','Unified Research Explorer','統合研究探索'),
 'federation':('연합형 연구 구조','Research Federation','連合型研究構造'),
 'timeline':('연구 기록 타임라인','Research record timeline','研究記録タイムライン'),
 'notice':('공개 검토 자료의 스냅샷입니다. 실시간 현황이나 실측 성과가 아닙니다.','Reviewed public snapshot, not live status or measured results.','公開確認資料のスナップショットです。リアルタイムの状況や実測成果ではありません。'),
 'boundary':('독립 프로젝트의 문서상 연결입니다. 운영 권한, API 통합 또는 공식 제휴를 뜻하지 않습니다.','Documentary links between independent projects, not shared authority, API integration or official affiliation.','独立プロジェクト間の文書上の接続です。運営権限、API統合、公式提携を示しません。'),
 'query':('모든 연구 자료 검색','Search all research records','全研究資料を検索'),
 'type':('자료 유형','Record type','資料の種類'),
 'all':('전체','All','すべて'),
 'project':('프로젝트','Projects','プロジェクト'),
 'domain':('연구 분야','Research domains','研究分野'),
 'question':('탐구 질문','Questions','研究の問い'),
 'evidence':('문서 근거','Documentary evidence','文書根拠'),
 'relation':('지식 관계','Knowledge relations','知識関係'),
 'evolution':('연구 진화 기록','Evolution records','研究進化記録'),
 'document':('공개 연구 문서','Public research documents','公開研究文書'),
 'reset':('초기화','Reset','リセット'),
 'empty':('일치하는 자료가 없습니다.','No matching records.','一致する資料がありません。'),
 'results':('검색 결과','Results','検索結果'),
 'more':('더 보기','Show more','さらに表示'),
 'open':('관련 자료 열기','Open related record','関連資料を開く'),
 'graph':('선택한 그래프 노드로 탐색','Explore selected graph node','選択したグラフノードから探索'),
 'node':('그래프에서 보기','View in graph','グラフで表示'),
 'source':('출처','Source','出典'),
 'background':('참고 문헌 · 실험 결과 아님','Background document · not an experimental result','参考文献・実験結果ではない'),
 'documentary':('문서 근거 · 실측 아님','Documentary evidence · not measurement','文書根拠・実測ではない'),
 'related_domains':('관련 연구 분야','Related research domains','関連研究分野'),
 'related_projects':('관련 프로젝트','Related projects','関連プロジェクト'),
 'methods':('연구 방법','Research methods','研究方法'),
 'thematic':('주제상 연결','Thematic connection','主題上の接続'),
 'documented':('문서 근거 연결','Documentary connection','文書根拠の接続'),
 'proposed':('미검증 제안','Unverified proposal','未検証の提案'),
 'date':('카탈로그 기준일','Catalog cutoff','カタログ基準日'),
 'release':('릴리스','Release','リリース'),
 'paths':('등록된 연구 연결 경로','Registered research paths','登録済み研究経路'),
 'recorded':('기록일 (사건 발생일 아님)','Recorded date (not event date)','記録日（発生日ではない）'),
 'history':('버전 변경 이력','Release change history','版の変更履歴'),
 'nojs':('검색에는 JavaScript가 필요합니다. 기존 연구 지도와 자료는 아래에서 읽을 수 있습니다.','Search requires JavaScript; existing research records remain available below.','検索にはJavaScriptが必要です。既存の研究資料は下で閲覧できます。'),
}
def e(s):return escape(str(s),quote=True)
def label(k,l):return LABELS[k][LANGS.index(l)]
def translated(s,m):return {l:frontier.t(s,l,m) for l in LANGS}

def records(graph,evolution,evidence,docs,m):
    ns={n['id']:n for n in graph['nodes']};out=[]
    def add(key,kind,title,summary,href,status='',source='',nodes=(),source_role='source'):
        out.append(dict(id=key,kind=kind,title=title,summary=summary,href=href,status=status,source=source,source_role=source_role,nodes=list(dict.fromkeys(nodes))))
    for n in graph['nodes']:
        key=n['id'];kind=n['kind'];links=[x['to'] if x['from']==key else x['from'] for x in graph['relations'] if key in (x['from'],x['to'])]
        source=evidence[key.split(':',1)[1]]['source_url'] if kind=='evidence' else ('https://github.com/teamprotofelix/'+key.split(':',1)[1] if kind=='project' else '')
        add(key,kind,translated(n['title'],m),translated(n['description'],m),n['anchor'],n['status'],source,[key,*links], 'documentary' if kind=='evidence' else 'source')
    for i,x in enumerate(graph['relations']):
        a,b=ns[x['from']],ns[x['to']]
        title={l:frontier.t(a['title'],l,m)+' → '+frontier.t(b['title'],l,m) for l in LANGS}
        source=evidence[x['evidence_ref']]['source_url'] if x.get('evidence_ref') else ''
        add('relation:'+str(i),'relation',title,translated(x['rationale'],m),'#constellation',x['relation_type'],source,[a['id'],b['id']], 'documentary' if x['relation_type']=='documented' else 'background')
    for t in evolution['tracks']:
        for stage in t['stages']:
            phase=stage['phase'];key='evo-'+t['id']+'-'+phase
            title={l:t['title'][l]+' · '+observatory.LABELS[phase][LANGS.index(l)] for l in LANGS}
            add(key,'evolution',title,stage['text'],'#'+key,stage['status'],evidence[t['evidence']]['source_url'],['project:'+t['project'],'question:'+t['question'],'evidence:'+t['evidence']], 'documentary' if phase=='evidence' else 'background')
    for event in evolution['events']:
        key='evo-'+event['id']
        add(key,'evolution',event['title'],event['text'],'#'+key,event['status'],observatory.BASE+event['source_path'])
    for _,title,summary,path in docs:
        if path.endswith('.md'):add('document:'+path,'document',translated(title,m),translated(summary,m),BASE+path,'',BASE+path)
    if len({r['id'] for r in out})!=len(out):raise ValueError('duplicate explorer record')
    return out

def paths(graph,evolution):
    edges={frozenset((x['from'],x['to'])):x['relation_type'] for x in graph['relations']}
    out=[]
    for t in evolution['tracks']:
        q,p,ev='question:'+t['question'],'project:'+t['project'],'evidence:'+t['evidence']
        if edges.get(frozenset((q,p)))!='thematic' or edges.get(frozenset((p,ev)))!='documented':raise ValueError('unregistered track edge')
        for d in graph['nodes']:
            if d['kind']=='domain' and edges.get(frozenset((d['id'],q)))=='thematic':out.append((d['id'],q,p,ev,t['id']))
    return out

class IDs(HTMLParser):
    def __init__(self):super().__init__();self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])

def localized_index(data, lang, catalog, graph, domains, questions, resources, evidence, m):
    """Context derives from validated catalog/registry fields, not inferred edges."""
    domain_by={d['id']:d for d in domains['domains']}
    project_by={p['repo']:p for p in catalog['projects']}
    method_by={v['id']:v for v in domains['methods']}
    resource_by={r['id']:r for r in resources['resources']}
    question_by={q['id']:q for q in questions['questions']}
    ns={n['id']:n for n in graph['nodes']}
    def uniq(items):return list(dict.fromkeys(items))
    def context(node_id):
        kind, key=node_id.split(':',1)
        if kind=='project':
            p=project_by[key]
            return p['domains'],[key],p['methods']
        if kind=='question':
            q=question_by[key]
            return q['domain_ids'],q['project_ids'],[]
        if kind=='evidence':
            ev=evidence[key];r=resource_by[ev['resource_id']]
            return r['domain_ids'],ev['project_ids'],[]
        if kind=='domain':
            return [key],[p['repo'] for p in catalog['projects'] if key in p['domains']],[]
        return [],[],[]
    def names(ids, table):
        return [dict(id=k,title=frontier.t(table[k]['title'],lang,m)) for k in ids]
    index=[]
    for r in data:
        # Node records use their own registered metadata; relation/evolution records use their explicit endpoints.
        seeds=[r['id']] if r['id'] in ns else r['nodes']
        refs=[context(n) for n in seeds if n in ns]
        ds,ps,ms=(uniq(k for ref in refs for k in ref[i]) for i in range(3))
        related_domains=names(ds,domain_by)
        related_projects=names(ps,project_by)
        methods=names(ms,method_by)
        terms=[r['id'],r['status'],*r['title'].values(),*r['summary'].values(),*r['nodes'],*LABELS[r['kind']]]
        for ids,table in ((ds,domain_by),(ps,project_by),(ms,method_by)):
            for key in ids:
                terms.extend([key,*translated(table[key]['title'],m).values()])
                if table[key].get('en'):terms.append(table[key]['en'])
        if r['kind']=='project':
            p=project_by[r['id'].split(':',1)[1]]
            cat=next(c for c in catalog['categories'] if c['id']==p['category'])
            terms.extend([cat['id'],cat['en'],*translated(cat['title'],m).values()])
        if r['kind']=='relation':
            status=label(r['status'],lang)
            terms.extend(LABELS[r['status']])
        elif r['kind']=='evolution':
            status=observatory.LABELS[r['status']][LANGS.index(lang)]
            terms.extend(observatory.LABELS[r['status']])
        else:status=r['status']
        index.append(dict(id=r['id'],kind=r['kind'],title=r['title'][lang],summary=r['summary'][lang],
                          href=r['href'],status=r['status'],status_label=status,source=r['source'],
                          source_role=r['source_role'],nodes=r['nodes'],related_domains=related_domains,
                          related_projects=related_projects,methods=methods,search=' '.join(uniq(terms))))
    return index

def render_page(html,l,catalog,graph,evolution,evidence,docs,m,domains,questions,resources):
    L=lambda k:e(label(k,l))
    T=lambda s:e(frontier.t(s,l,m))
    ns={n['id']:n for n in graph['nodes']}
    data=records(graph,evolution,evidence,docs,m)
    parser=IDs();parser.feed(html);parser.close()
    for r in data:
        if r['href'].startswith('#') and r['href'][1:] not in parser.ids:raise ValueError('missing explorer target '+r['href'])
    index=localized_index(data,l,catalog,graph,domains,questions,resources,evidence,m)
    counts={k:sum(r['kind']==k for r in data) for k in KINDS}
    overview='<section class="wrap section fed" id="hq-overview"><h2>'+L('overview')+'</h2><p>'+L('notice')+'</p><dl class="fed-grid">'
    overview+=''.join('<div><dt>'+L(k)+'</dt><dd>'+str(counts[k])+'</dd></div>' for k in KINDS if k!='document')
    overview+='<div><dt>'+L('release')+'</dt><dd>v'+e(catalog['version'])+'</dd></div><div><dt>'+L('date')+'</dt><dd>'+e(catalog['snapshot'])+'</dd></div></dl></section>'
    explorer='<section class="wrap section fed" id="research-explorer"><h2>'+L('explorer')+'</h2><p>'+L('notice')+'</p><div id="fed-controls" hidden><div class="fed-controls"><label for="fed-query">'+L('query')+'<input id="fed-query" type="search" autocomplete="off"></label><label for="fed-type">'+L('type')+'<select id="fed-type"><option value="all">'+L('all')+'</option>'
    explorer+=''.join('<option value="'+k+'">'+L(k)+'</option>' for k in KINDS)
    explorer+='</select></label><button type="button" id="fed-reset">'+L('reset')+'</button><button type="button" id="fed-graph">'+L('graph')+'</button></div><p role="status" id="fed-count"></p><p id="fed-empty" hidden>'+L('empty')+'</p><div id="fed-results" class="fed-results"></div><button type="button" id="fed-more" hidden>'+L('more')+'</button></div><noscript><p>'+L('nojs')+'</p></noscript>'
    explorer+='<script type="application/json" id="fed-data">'+frontier.json_script({'records':index,'labels':{k:label(k,l) for k in LABELS}})+'</script></section>'
    federation='<section class="wrap section fed" id="research-federation"><h2>'+L('federation')+'</h2><p>'+L('boundary')+'</p><ul class="fed-grid">'
    for p in FEDERATION:
        n=ns['project:'+p];federation+='<li><a href="'+e(n['anchor'])+'">'+T(n['title'])+'</a><p>'+T(n['description'])+'</p></li>'
    federation+='</ul><h3>'+L('paths')+'</h3><p>'+L('boundary')+'</p><ul class="fed-paths">'
    for d,q,p,ev,t in paths(graph,evolution):
        items=['<a href="'+e(ns[n]['anchor'])+'">'+T(ns[n]['title'])+'</a>' for n in (d,q,p,ev)]
        title=next(x['title'][l] for x in evolution['tracks'] if x['id']==t)
        federation+='<li>'+' <span aria-hidden="true">→</span> '.join(items+['<a href="#evo-'+e(t)+'">'+e(title)+'</a>'])+' <small>'+L('thematic')+' / '+L('documented')+'</small></li>'
    federation+='</ul></section>'
    timeline='<section class="wrap section fed" id="research-timeline"><h2>'+L('timeline')+'</h2><p>'+L('recorded')+'</p><ol>'
    for r in sorted(evolution['tracks']+evolution['events'],key=lambda r:(r['recorded_at'],r['id']),reverse=True):
        timeline+='<li><time datetime="'+e(r['recorded_at'])+'">'+e(r['recorded_at'])+'</time> · <a href="#evo-'+e(r['id'])+'">'+e(r['title'][l])+'</a></li>'
    timeline+='</ol><p><a href="'+BASE+'CHANGELOG.md">'+L('history')+'</a></p></section>'
    for old,new in [('<section class="wrap section mission-section"',overview+explorer+'<section class="wrap section mission-section"'),('<section class="section feature-section"',federation+'<section class="section feature-section"'),('</main>',timeline+'</main>'),('</nav>','<a href="#research-explorer">'+L('explorer')+'</a></nav>'),('</head>','<link rel="stylesheet" href="assets/federated.css"><script defer src="assets/federated.js"></script></head>')]:
        if html.count(old)!=1:raise ValueError('missing/ambiguous HQ anchor: '+old)
        html=html.replace(old,new,1)
    return html

def validate_draft(r,graph):
    fields={'schema_version','id','question_id','project_id','hypothesis','method','environment','inputs','expected','actual','reproduction','mismatch','evidence_level','limitations','review_status','visibility','source_commit','source_url','next_steps'}
    if not isinstance(r,dict) or set(r)!=fields or type(r['schema_version']) is not int or r['schema_version']!=2:raise ValueError('record schema')
    for f in fields-{'schema_version','actual','inputs'}:
        if not isinstance(r[f],str):raise ValueError('invalid field '+f)
    if not isinstance(r['inputs'],dict):raise ValueError('inputs must be an object')
    ids={n['id'] for n in graph['nodes']}
    if 'question:'+r['question_id'] not in ids or 'project:'+r['project_id'] not in ids:raise ValueError('unknown reference')
    if (r['visibility'],r['review_status'],r['evidence_level'],r['actual'])!=('private','draft','PROPOSED',None):raise ValueError('v2 is draft-only; no measured/public claims')
    if not observatory.ident(r['id']):raise ValueError('invalid ID')
    return r
