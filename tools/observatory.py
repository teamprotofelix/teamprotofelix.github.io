"""Evolution Observatory: reviewed documentary records and explicitly proposed work."""
from datetime import date
from html import escape
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ('ko', 'en', 'ja')
STAGES = ('question', 'hypothesis', 'experiment', 'evidence', 'reflection', 'evolution')
STATES = ('proposed', 'documented', 'limitation')
PHASE_STATE = dict(zip(STAGES, ('proposed', 'proposed', 'proposed', 'documented', 'limitation', 'proposed')))
BASE = 'https://github.com/teamprotofelix/teamprotofelix.github.io/blob/5f290595e03ed55a3e3bb54025f8b6276bf259da/'
LABELS = {
 'title': ('연구 진화 관측소', 'Evolution Observatory', '研究進化観測所'),
 'intro': ('질문에서 다음 질문까지: 연구 과정과 문서 근거, 한계, 후속 계획을 함께 기록합니다.', 'From question to next question: follow research proposals, documentary evidence, limitations and next steps.', '問いから次の問いへ。研究計画、文書根拠、限界、次の展開を記録します。'),
 'notice': ('제안된 실험은 수행 결과가 아닙니다. 문서 근거는 실측 증거가 아니며 기록일은 사건 발생일이나 현재 운영 상태를 의미하지 않습니다.', 'Proposed experiments are not completed experiments. Documentary evidence is not measurement; record dates are not event dates or current service status.', '提案された実験は実施結果ではありません。文書根拠は実測証拠ではなく、記録日は発生日や現在の稼働状況を示しません。'),
 'asof': ('기록 기준일', 'Record cutoff', '記録基準日'), 'history': ('공개 변경·한계 기록', 'Public change and gap log', '公開変更・課題記録'),
 'search': ('연구 기록 검색', 'Search research records', '研究記録の検索'), 'filter': ('기록 상태', 'Record status', '記録状態'), 'all': ('전체', 'All', 'すべて'),
 'reset': ('초기화', 'Reset', 'リセット'), 'empty': ('일치하는 기록이 없습니다.', 'No matching records.', '一致する記録がありません。'),
 'count': ('표시 기록', 'Visible records', '表示記録'), 'project': ('프로젝트', 'Project', 'プロジェクト'), 'question': ('질문', 'Question', '問い'),
 'hypothesis': ('가설', 'Hypothesis', '仮説'), 'experiment': ('실험', 'Experiment', '実験'), 'evidence': ('근거', 'Evidence', '根拠'),
 'reflection': ('성찰', 'Reflection', '省察'), 'evolution': ('진화', 'Evolution', '進化'), 'proposed': ('제안 · 미수행', 'Proposed · not performed', '提案・未実施'),
 'documented': ('문서 확인', 'Documented', '文書確認'), 'limitation': ('한계 · 미검증', 'Limitation · unverified', '限界・未検証'),
 'source': ('고정 원본', 'Pinned source', '固定原典'), 'recorded': ('기록일', 'Recorded', '記録日'), 'archive': ('과거 기록 · 현재성 미확인', 'Historical record · not current verification', '過去の記録・現状未確認'),
 'download': ('연구 기록 JSON', 'Research log JSON', '研究記録 JSON'), 'guide': ('기록 정책 및 재현 방법', 'Record policy and reproduction', '記録方針と再現方法'),
 'nojs': ('JavaScript 없이도 전체 기록을 읽을 수 있습니다.', 'All records remain readable without JavaScript.', 'JavaScriptなしでも全記録を閲覧できます。'),
}

def require(ok, message):
    if not ok: raise ValueError(message)

def ident(value):
    return isinstance(value, str) and bool(re.fullmatch(r'[a-z][a-z0-9-]*', value))

def valid_date(value):
    require(isinstance(value, str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', value)), 'invalid record date')
    return date.fromisoformat(value)

def localized(value):
    require(isinstance(value, dict) and set(value) == set(LANGS), 'all three languages required')
    require(all(isinstance(s, str) and s.strip() for s in value.values()), 'empty localized content')
    require(not any(re.search('[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]', value[l]) for l in ('en','ja')), 'untranslated text')

def load(catalog, questions, evidence, data=None):
    if data is None: data = json.loads((ROOT/'data/evolution.json').read_text(encoding='utf-8'))
    require(isinstance(data, dict) and set(data) == {'schema_version','as_of','tracks','events'}, 'evolution schema')
    require(type(data['schema_version']) is int and data['schema_version'] == 1, 'schema version')
    cutoff = valid_date(data['as_of'])
    projects = {p['repo'] for p in catalog['projects']}
    qs = {q['id']: q for q in questions['questions']}
    require(isinstance(data['tracks'], list) and bool(data['tracks']) and isinstance(data['events'], list), 'record arrays')
    ids = set()
    def unique(item):
        require(ident(item) and item not in ids, 'duplicate/invalid record ID')
        ids.add(item)
    def dated(value): require(valid_date(value) <= cutoff, 'record after cutoff')
    for track in data['tracks']:
        require(set(track) == {'id','project','question','evidence','recorded_at','title','stages','visibility','review_status'}, 'track schema')
        unique(track['id']); dated(track['recorded_at']); localized(track['title'])
        require((track['visibility'],track['review_status']) == ('public','approved'), 'publication not approved')
        p,q,e = track['project'],track['question'],track['evidence']
        require(p in projects and q in qs and e in evidence, 'dangling research reference')
        ev = evidence[e]
        require(p in qs[q]['project_ids'] and p in ev['project_ids'] and q in ev['question_ids'], 'unrelated evidence')
        require(ev['kind']=='DOCUMENT' and ev['visibility']=='public' and ev['review_status']=='approved', 'documentary source required')
        require(valid_date(ev['checked_at']) <= valid_date(track['recorded_at']), 'source checked after record')
        require(isinstance(track['stages'],list) and len(track['stages']) == len(STAGES), 'six-stage sequence required')
        for phase, entry in zip(STAGES, track['stages']):
            require(set(entry)=={'phase','status','text'} and entry['phase']==phase and entry['status']==PHASE_STATE[phase], 'invalid phase/status')
            localized(entry['text'])
    for event in data['events']:
        require(set(event)=={'id','recorded_at','status','title','text','source_path','visibility','review_status'}, 'event schema')
        unique(event['id']);dated(event['recorded_at']);localized(event['title']);localized(event['text'])
        require((event['visibility'],event['review_status'])==('public','approved'), 'publication not approved')
        require(event['status'] in ('documented','limitation'), 'event status')
        require(event['source_path'] in ('CHANGELOG.md','.github/workflows/pages.yml','docs/VALIDATION_V0.6.0.md','docs/PWA_RECOVERY.md'), 'unapproved source')
    return data

def e(value): return escape(str(value), quote=True)

def render_page(html, lang, data, evidence):
    """Inject an independently localized section after the existing localization pass."""
    if lang not in LANGS: raise ValueError('locale')
    def t(key): return e(LABELS[key][LANGS.index(lang)])
    def local(obj): return e(obj[lang])
    def search(*values): return e(' '.join(s for v in values for s in (v.values() if isinstance(v,dict) else [v])))
    def link(href, label, external=False):
        attrs=' target="_blank" rel="noopener noreferrer"' if external else ''
        return f'<a href="{e(href)}"{attrs}>{label}</a>'
    out = [f'<section class="wrap section evo" id="evolution" aria-labelledby="evo-title"><div class="section-head"><div><span class="kicker">EVOLUTION / 0.7.0</span><h2 id="evo-title">{t("title")}</h2></div><p>{t("intro")}</p></div>',
           f'<p class="evo-notice">{t("notice")}</p><p class="evo-meta">{t("asof")}: <time datetime="{e(data["as_of"])}">{e(data["as_of"])}</time> · {t("archive")}</p>',
           f'<div id="evo-controls" class="evo-controls" hidden><label for="evo-search">{t("search")}<input id="evo-search" type="search" autocomplete="off"></label><label for="evo-filter">{t("filter")}<select id="evo-filter">'+''.join(f'<option value="{s}">{t(s)}</option>' for s in ('all',*STATES))+f'</select></label><button id="evo-reset" type="button">{t("reset")}</button><p role="status">{t("count")}: <span id="evo-count"></span></p></div><noscript><p>{t("nojs")}</p></noscript>']
    for track in data['tracks']:
        p,q,eid=track['project'],track['question'],track['evidence']; ev=evidence[eid]
        out.append(f'<article class="evo-track" id="evo-{e(track["id"])}"><header><h3>{local(track["title"])}</h3><p class="evo-meta">{t("recorded")}: <time datetime="{e(track["recorded_at"])}">{e(track["recorded_at"])}</time></p><div class="evo-links">{link("#project-"+p.lower(),t("project")+" · "+e(p))}{link("#question-"+q,t("question"))}{link("#evidence-"+eid,t("evidence")+" · "+e(eid))}{link(ev["source_url"],t("source"),True)}</div></header><ol class="evo-steps">')
        for n,entry in enumerate(track['stages'],1):
            phase,status=entry['phase'],entry['status']; idx=search(track['title'],entry['text'],p,q,eid,dict(zip(LANGS,LABELS[phase])),dict(zip(LANGS,LABELS[status])))
            out.append(f'<li class="evo-record" data-evo-status="{status}" data-evo-search="{idx}" id="evo-{e(track["id"])}-{phase}"><div class="evo-phase"><span class="evo-number">{n:02}</span><h4>{t(phase)}</h4></div><span class="evo-status">{t(status)}</span><p>{local(entry["text"])}</p></li>')
        out.append('</ol></article>')
    out.append(f'<h3 id="evo-history-heading">{t("history")}</h3><div class="evo-history" aria-labelledby="evo-history-heading">')
    for event in sorted(data['events'],key=lambda x:x['recorded_at'],reverse=True):
        status=event['status']; idx=search(event['title'],event['text'],dict(zip(LANGS,LABELS[status])))
        out.append(f'<article class="evo-record" id="evo-{e(event["id"])}" data-evo-status="{status}" data-evo-search="{idx}"><time datetime="{e(event["recorded_at"])}">{e(event["recorded_at"])}</time><h4>{local(event["title"])}</h4><span class="evo-status">{t(status)}</span><p>{local(event["text"])}</p>{link(BASE+event["source_path"],t("source"),True)}</article>')
    out.append(f'</div><p id="evo-empty" hidden>{t("empty")}</p><div class="evo-links"><a href="assets/evolution.json" download>{t("download")}</a>{link("https://github.com/teamprotofelix/teamprotofelix.github.io/blob/main/docs/EVOLUTION_OBSERVATORY.md",t("guide"),True)}</div></section>')
    replacements = {'</head>':'<link rel="stylesheet" href="assets/evolution.css"><script defer src="assets/evolution.js"></script></head>', '</nav>':f'<a href="#evolution">{t("title")}</a></nav>', '</main>':''.join(out)+'</main>'}
    for old,new in replacements.items():
        require(html.count(old)==1, 'missing/ambiguous page integration anchor: '+old)
        html=html.replace(old,new,1)
    return html
