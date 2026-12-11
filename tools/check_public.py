"""Opt-in public repository/link audit. No tokens, redirects, private metadata or automatic edits."""
import argparse, datetime, http.client, ipaddress, json, re, socket, ssl
from pathlib import Path
from urllib.parse import urlsplit, quote
ROOT=Path(__file__).resolve().parents[1]
SHA=re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')
REPO=re.compile(r'[A-Za-z0-9_.-]+\Z')
STATUSES={'ok','redirect','missing','restricted','rate_limited','http_error','timeout','network_error','blocked','invalid_response','not_checked','unavailable'}
CHANGES={'unchanged','changed','baseline_needed','not_checked','review_required'}
def safe_host(host):
    return host in {'api.github.com','teamprotofelix.github.io','moip.ai.kr','caipex.site'} or bool(host and (host.endswith('.moip.ai.kr') or host.endswith('.caipex.site')))
def get(url,method='GET',read_json=False,timeout=8):
    """Pin public DNS address to the TLS connection; do not follow redirects or read site bodies."""
    conn=None
    try:
        u=urlsplit(url)
        if u.scheme!='https' or u.username or u.password or u.port not in (None,443) or not safe_host(u.hostname) or u.fragment or u.query:return 'blocked',None
        addresses=socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM)
        ips=[v[4][0] for v in addresses]
        if not ips or any(not ipaddress.ip_address(ip).is_global or ipaddress.ip_address(ip).is_multicast or ipaddress.ip_address(ip).is_reserved for ip in ips):return 'blocked',None
        conn=http.client.HTTPSConnection(u.hostname,443,timeout=timeout,context=ssl.create_default_context())
        # HTTPSConnection still uses original hostname for certificate verification/SNI.
        conn._create_connection=lambda address,timeout,source_address=None:socket.create_connection((ips[0],443),timeout,source_address)
        conn.request(method,u.path or '/',headers={'User-Agent':'TeamProtoFelix-HQ-public-audit/0.5','Accept':'application/vnd.github+json' if read_json else '*/*'})
        response=conn.getresponse();code=response.status
        if code==429 or (code==403 and response.getheader('X-RateLimit-Remaining')=='0'):return 'rate_limited',None
        if 300<=code<400:return 'redirect',None
        if code in (404,410):return 'missing',None
        if code in (401,403):return 'restricted',None
        if not 200<=code<300:return 'http_error',None
        if not read_json:return 'ok',None
        body=response.read(262145)
        if len(body)>262144:return 'invalid_response',None
        try:return 'ok',json.loads(body)
        except (ValueError,UnicodeError):return 'invalid_response',None
    except (TimeoutError,socket.timeout):return 'timeout',None
    except (OSError,http.client.HTTPException,ValueError):return 'network_error',None
    finally:
        if conn:conn.close()

def inspect(p,prior,request=get):
    name=p['repo']; row={'repo':name,'repository_status':'not_checked','website_status':'not_checked','readme_sha':None,'change':'not_checked'}
    if not REPO.fullmatch(name) or name in ('.','..'):raise ValueError('invalid known repository')
    url='https://api.github.com/repos/teamprotofelix/'+quote(name,safe='')
    status,obj=request(url,read_json=True)
    if status=='ok':
        # Never export response fields unless the exact repository is explicitly public.
        if not isinstance(obj,dict) or obj.get('private') is not False or obj.get('visibility')!='public' or not isinstance(obj.get('full_name'),str) or obj['full_name'].casefold()!=('teamprotofelix/'+name).casefold():status='unavailable'
    row['repository_status']=status
    if status!='ok':row['change']='review_required';return row
    status,doc=request(url+'/readme',read_json=True)
    row['repository_status']=status
    if status=='ok' and isinstance(doc,dict) and isinstance(doc.get('sha'),str) and SHA.fullmatch(doc['sha']):
        row['readme_sha']=doc['sha'];row['change']='baseline_needed' if not prior else ('unchanged' if prior==doc['sha'] else 'changed')
    else:
        if status=='ok':row['repository_status']='invalid_response'
        row['change']='review_required'
    if p['website']:row['website_status']=request(p['website'],method='HEAD')[0]
    return row

def run(catalog,evidence,previous=None,request=get,now=None):
    baselines={x['project_ids'][0]:x['source_blob'] for x in evidence['evidence']}
    if previous:
        validate(previous,catalog)
        for x in previous['rows']:
            if x['readme_sha']:baselines[x['repo']]=x['readme_sha']
    rows=[];limited=False
    for p in catalog['projects']:
        if limited:
            rows.append({'repo':p['repo'],'repository_status':'not_checked','website_status':'not_checked','readme_sha':None,'change':'not_checked'});continue
        x=inspect(p,baselines.get(p['repo']),request);rows.append(x)
        limited=x['repository_status']=='rate_limited'
    return {'schema_version':1,'checked_at':now or datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'rows':rows}
def validate(data,catalog):
    if set(data)!={'schema_version','checked_at','rows'} or type(data['schema_version']) is not int or data['schema_version']!=1 or not isinstance(data['rows'],list):raise ValueError('audit schema')
    known={p['repo']:p for p in catalog['projects']}
    if data['checked_at'] is None:
        if data['rows']:raise ValueError('unrun report must be empty')
        return data
    dt=datetime.datetime.fromisoformat(data['checked_at'])
    if dt.tzinfo is None:raise ValueError('offset-aware audit timestamp required')
    seen=set()
    for x in data['rows']:
        if set(x)!={'repo','repository_status','website_status','readme_sha','change'} or x['repo'] not in known or x['repo'] in seen:raise ValueError('audit row')
        seen.add(x['repo'])
        if x['repository_status'] not in STATUSES or x['website_status'] not in STATUSES or x['change'] not in CHANGES:raise ValueError('audit status')
        if x['readme_sha'] is not None and (x['repository_status']!='ok' or not isinstance(x['readme_sha'],str) or not SHA.fullmatch(x['readme_sha'])):raise ValueError('audit sha')
        if (x['change'] in {'unchanged','changed','baseline_needed'})!=(x['readme_sha'] is not None):raise ValueError('audit change')
        if not known[x['repo']]['website'] and x['website_status']!='not_checked':raise ValueError('missing website')
    # An older approved report may cover a subset of the current catalog.
    return data

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=ROOT/'audit-report.json');parser.add_argument('--baseline',type=Path);args=parser.parse_args()
    # No writes inside tracked source/data/site paths. A report is a review proposal only.
    output=args.output.resolve()
    if output.is_relative_to(ROOT) and output!=ROOT/'audit-report.json':parser.error('use audit-report.json or an output outside the repository')
    from build import load
    c=load();ev=json.loads((ROOT/'data/evidence.json').read_text());previous=json.loads(args.baseline.read_text()) if args.baseline else None
    report=run(c,ev,previous);validate(report,c);output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Review proposal written:',output.name,'— no catalog edits or deployment')
if __name__=='__main__':main()
