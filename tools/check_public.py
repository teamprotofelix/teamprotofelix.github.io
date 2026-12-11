"""Opt-in public repository/link audit. No tokens, redirects, private metadata or automatic edits."""
import argparse, datetime, hashlib, http.client, ipaddress, json, re, socket, ssl
from email.utils import parsedate_to_datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit, quote
ROOT=Path(__file__).resolve().parents[1]
SHA=re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')
REPO=re.compile(r'[A-Za-z0-9_.-]+\Z')
STATUSES={'ok','redirect','missing','restricted','rate_limited','http_error','timeout','network_error','blocked','invalid_response','not_checked','unavailable'}
CHANGES={'unchanged','changed','baseline_needed','not_checked','review_required'}
def safe_host(host):
    return host in {'api.github.com','teamprotofelix.github.io','moip.ai.kr','caipex.site'} or bool(host and (host.endswith('.moip.ai.kr') or host.endswith('.caipex.site')))

def utc_now():
    return datetime.datetime.now(datetime.timezone.utc)


def retry_time(response):
    """Return the latest valid wait deadline provided by GitHub."""
    deadlines = []
    remaining = response.getheader('X-RateLimit-Remaining')
    reset = response.getheader('X-RateLimit-Reset')
    retry = response.getheader('Retry-After')
    if remaining in (None, '0') and reset:
        try:
            deadlines.append(datetime.datetime.fromtimestamp(int(reset), datetime.timezone.utc))
        except (ValueError, OverflowError, OSError):
            pass
    if retry:
        try:
            if retry.isdecimal():
                deadlines.append(utc_now() + datetime.timedelta(seconds=int(retry)))
            else:
                date = parsedate_to_datetime(retry)
                if date.tzinfo is None:
                    date = date.replace(tzinfo=datetime.timezone.utc)
                deadlines.append(date.astimezone(datetime.timezone.utc))
        except (ValueError, OverflowError, TypeError, IndexError):
            pass
    return max(deadlines).isoformat() if deadlines else None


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
        if code == 429 or (code == 403 and (
            response.getheader('X-RateLimit-Remaining') == '0'
            or (read_json and response.getheader('Retry-After') is not None)
        )):
            return 'rate_limited', retry_time(response) if read_json else None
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

def unchecked_row(name):
    return {'repo': name, 'repository_status': 'not_checked', 'website_status': 'not_checked',
            'readme_sha': None, 'change': 'not_checked'}


def inspect(p,prior,request=get):
    name=p['repo']; row=unchecked_row(name)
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
    if p['website'] and status != 'rate_limited':
        row['website_status']=request(p['website'],method='HEAD')[0]
    return row


def input_signature(projects, baselines):
    inputs = [(p['repo'], p['website'], baselines.get(p['repo'])) for p in projects]
    return hashlib.sha256(json.dumps(inputs, ensure_ascii=False).encode('utf-8')).hexdigest()


def validate_checkpoint(state, catalog, signature):
    if (not isinstance(state, dict)
            or set(state) != {'schema_version', 'inputs', 'status', 'retry_at', 'rows'}
            or type(state['schema_version']) is not int or state['schema_version'] != 1
            or state['inputs'] != signature):
        raise ValueError('checkpoint does not match the current catalog and baseline')
    rows = state['rows']
    projects = catalog['projects']
    validate({'schema_version': 1, 'checked_at': utc_now().isoformat(), 'rows': rows}, catalog)
    if ([row['repo'] for row in rows] != [p['repo'] for p in projects[:len(rows)]]
            or any(row['repository_status'] in {'not_checked', 'rate_limited'} for row in rows)):
        raise ValueError('invalid checkpoint progress')
    status = state['status']
    if status == 'rate_limited' and len(rows) < len(projects):
        if state['retry_at'] is not None and datetime.datetime.fromisoformat(state['retry_at']).tzinfo is None:
            raise ValueError('offset-aware retry time required')
    elif status != 'in_progress' or state['retry_at'] is not None:
        raise ValueError('invalid checkpoint status')


def run(catalog, evidence, previous=None, request=get, now=None, *, resume=None, save=None):
    projects = catalog['projects']
    checked_at = now or utc_now().isoformat(timespec='seconds')
    baselines = {x['project_ids'][0]: x['source_blob'] for x in evidence['evidence']}
    if previous:
        validate(previous, catalog)
        for x in previous['rows']:
            if x['readme_sha']:
                baselines[x['repo']] = x['readme_sha']
    signature = input_signature(projects, baselines)
    if resume is not None:
        validate_checkpoint(resume, catalog, signature)
        state = dict(resume, rows=list(resume['rows']))
    else:
        state = {'schema_version': 1, 'inputs': signature, 'status': 'in_progress',
                 'retry_at': None, 'rows': []}
        if save:
            save(state)

    def track_request(url, **kwargs):
        status, data = request(url, **kwargs)
        if status == 'rate_limited' and kwargs.get('read_json'):
            state['retry_at'] = data
        return status, data

    rows = state['rows']
    retry_at = state['retry_at']
    if retry_at is None or datetime.datetime.fromisoformat(retry_at) <= datetime.datetime.fromisoformat(checked_at):
        for p in projects[len(rows):]:
            state.update(status='in_progress', retry_at=None)
            row = inspect(p, baselines.get(p['repo']), track_request)
            if row['repository_status'] == 'rate_limited':
                state['status'] = 'rate_limited'
                if save:
                    save(state)
                break
            rows.append(row)
            if save:
                save(state)

    report_rows = rows + [unchecked_row(p['repo']) for p in projects[len(rows):]]
    if state['status'] == 'rate_limited':
        report_rows[len(rows)].update(repository_status='rate_limited', change='review_required')
    return {'schema_version': 1, 'checked_at': checked_at, 'rows': report_rows}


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

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path, data):
    # Replace only after writing and closing the adjacent temporary file.
    stream = NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            stream.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'audit-report.json')
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--resume', action='store_true', help='continue from the checkpoint for the selected output')
    args = parser.parse_args()
    output = args.output.resolve()
    checkpoint = output.with_suffix(output.suffix + '.checkpoint')
    if output.is_relative_to(ROOT) and output != ROOT / 'audit-report.json':
        parser.error('use audit-report.json or an output outside the repository')
    if args.baseline and args.baseline.resolve() in {output, checkpoint}:
        parser.error('use a separate file for --baseline')

    from build import load
    catalog = load()
    try:
        evidence = read_json(ROOT / 'data/evidence.json')
        previous = read_json(args.baseline) if args.baseline else None
        if args.resume and not checkpoint.is_file():
            parser.error(f'no checkpoint for {output.name}')
        state = read_json(checkpoint) if args.resume else None
        report = run(catalog, evidence, previous, resume=state,
                     save=lambda progress: write_json(checkpoint, progress))
        validate(report, catalog)
        write_json(output, report)
        if any(row['repository_status'] == 'rate_limited' for row in report['rows']):
            progress = read_json(checkpoint)
            print(f'Partial review proposal written: {output.name} '
                  f'({len(progress["rows"])}/{len(report["rows"])} repositories checked).')
            if progress['retry_at']:
                print('API retry time (UTC):', progress['retry_at'])
            print('Run with --resume and the same --output and --baseline to continue.')
        else:
            checkpoint.unlink(missing_ok=True)
            print('Review proposal written:', output.name)
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))


if __name__=='__main__':main()
