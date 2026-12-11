import unittest,sys,copy,json,socket
from contextlib import redirect_stdout
from functools import partial
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import check_public as a
P={'repo':'example','website':'https://example.moip.ai.kr/'}
C={'projects':[P]}; E={'evidence':[]}; SHA='a'*40
PUBLIC={'private':False,'visibility':'public','full_name':'teamprotofelix/example'}
class AuditTests(unittest.TestCase):
 def test_changed_and_unchanged(self):
  def req(url,**kw):return ('ok',{'sha':SHA} if url.endswith('/readme') else PUBLIC)
  for prior,status in [(None,'baseline_needed'),(SHA,'unchanged'),('b'*40,'changed')]:
   row=a.inspect(P,prior,req);self.assertEqual(row['change'],status);self.assertEqual(row['readme_sha'],SHA);self.assertEqual(row['website_status'],'ok')
 def test_private_no_export(self):
  calls=[]
  def req(url,**kw):calls.append(url);return 'ok',{'private':True,'visibility':'private','full_name':'teamprotofelix/example','secret':'do not export'}
  row=a.inspect(P,None,req);self.assertEqual(len(calls),1);self.assertEqual(row['repository_status'],'unavailable');self.assertNotIn('secret',str(row));self.assertIsNone(row['readme_sha'])
 def test_unavailable_status(self):
  for v in ('missing','restricted','redirect','timeout','network_error','rate_limited'):
   row=a.inspect(P,None,lambda *a,**k:(v,None));self.assertEqual(row['repository_status'],v);self.assertEqual(row['change'],'review_required');self.assertIsNone(row['readme_sha'])
 def test_rate_limit_stops(self):
  c={'projects':[P,dict(P,repo='next')]};calls=[]
  def req(url,**kw):calls.append(url);return 'rate_limited',None
  r=a.run(c,E,request=req);self.assertEqual(len(calls),1);self.assertEqual(r['rows'][1]['repository_status'],'not_checked');a.validate(r,c)
 def test_baseline(self):
  def req(url,**kw):return ('ok',{'sha':SHA} if url.endswith('/readme') else PUBLIC)
  r=a.run(C,E,request=req);self.assertEqual(a.run(C,E,previous=r,request=req)['rows'][0]['change'],'unchanged')
 def test_invalid_response(self):
  def req(url,**kw):return ('ok',{'sha':'bad'} if url.endswith('/readme') else PUBLIC)
  self.assertEqual(a.inspect(P,None,req)['repository_status'],'invalid_response')
 def test_report_validation(self):
  self.assertEqual(a.validate({'schema_version':1,'checked_at':None,'rows':[]},C)['rows'],[])
  r=a.run(C,E,request=lambda *a,**k:('missing',None));r['rows'][0]['secret']='private';self.assertRaises(ValueError,a.validate,r,C)
 def test_host_allowlist(self):
  for url in ('http://moip.ai.kr/','https://localhost/','https://moip.ai.kr.evil.test/','https://user@moip.ai.kr/','https://moip.ai.kr:444/'):
   self.assertEqual(a.get(url)[0],'blocked')
 def test_private_ip_blocked(self):
  with patch.object(a.socket,'getaddrinfo',return_value=[(2,1,6,'',('127.0.0.1',443))]):self.assertEqual(a.get('https://moip.ai.kr/')[0],'blocked')
 def test_http_status_and_timeout(self):
  with patch.object(a.socket,'getaddrinfo',return_value=[(2,1,6,'',('8.8.8.8',443))]),patch.object(a.http.client,'HTTPSConnection') as conn:
   response=conn.return_value.getresponse.return_value;response.getheader.return_value=None
   for code,expected in [(200,'ok'),(301,'redirect'),(404,'missing'),(403,'restricted'),(429,'rate_limited'),(500,'http_error')]:
    response.status=code;self.assertEqual(a.get('https://moip.ai.kr/',method='HEAD')[0],expected)
   conn.return_value.request.side_effect=socket.timeout();self.assertEqual(a.get('https://moip.ai.kr/')[0],'timeout')
class ResumeTests(unittest.TestCase):
 def test_resume_after_unauthenticated_quota(self):
  projects = [{'repo': f'repo-{i}', 'website': None} for i in range(50)]
  catalog = {'projects': projects}
  calls, checkpoints = [], []
  reset = '2026-12-11T09:00:00+00:00'

  def request(url, **kwargs):
   calls.append(url)
   if len(calls) == 61:
    return 'rate_limited', reset
   if url.endswith('/readme'):
    return 'ok', {'sha': SHA}
   return 'ok', dict(PUBLIC, full_name='teamprotofelix/' + url.rsplit('/', 1)[1])

  def save(progress):
   checkpoints.append(copy.deepcopy(progress))

  first = a.run(catalog, E, request=request, now='2026-12-11T08:30:00+00:00', save=save)
  state = checkpoints[-1]
  self.assertEqual(state['status'], 'rate_limited')
  self.assertEqual(state['retry_at'], reset)
  self.assertEqual(len(state['rows']), 30)
  self.assertEqual(first['rows'][30]['repository_status'], 'rate_limited')
  self.assertEqual(first['rows'][31]['repository_status'], 'not_checked')
  a.validate(first, catalog)

  waiting = a.run(catalog, E, request=request, now='2026-12-11T08:59:59+00:00', resume=state)
  self.assertEqual(waiting['rows'], first['rows'])
  self.assertEqual(len(calls), 61)

  complete = a.run(catalog, E, request=request, now=reset, resume=state, save=save)
  self.assertEqual(len(calls), 101)
  self.assertEqual(calls[61], calls[60])
  self.assertEqual(complete['rows'][:30], first['rows'][:30])
  self.assertEqual(len(checkpoints[-1]['rows']), 50)
  self.assertTrue(all(row['repository_status'] == 'ok' for row in complete['rows']))
  a.validate(complete, catalog)

 def test_readme_rate_limit_preserves_completed_checks(self):
  calls, checkpoints = [], []

  def request(url, method='GET', **kwargs):
   calls.append((url, method))
   if method == 'HEAD':
    return 'rate_limited', None
   if url.endswith('/next/readme') and calls.count((url, method)) == 1:
    return 'rate_limited', None
   if url.endswith('/readme'):
    return 'ok', {'sha': SHA}
   return 'ok', dict(PUBLIC, full_name='teamprotofelix/' + url.rsplit('/', 1)[1])

  catalog = {'projects': [P, dict(P, repo='next')]}
  a.run(catalog, E, request=request, save=lambda state: checkpoints.append(copy.deepcopy(state)))
  self.assertEqual([method for _, method in calls], ['GET', 'GET', 'HEAD', 'GET', 'GET'])
  report = a.run(catalog, E, request=request, resume=checkpoints[-1])
  self.assertEqual([method for _, method in calls[5:]], ['GET', 'GET', 'HEAD'])
  self.assertEqual([row['repository_status'] for row in report['rows']], ['ok', 'ok'])
  self.assertEqual(report['rows'][0]['website_status'], 'rate_limited')

 def test_cli_resume_after_interruption(self):
  catalog = {'projects': [P, dict(P, repo='next')]}
  calls = []

  def request(url, **kwargs):
   calls.append(url)
   if url.endswith('/next') and calls.count(url) == 1:
    raise KeyboardInterrupt()
   return 'missing', None

  with TemporaryDirectory() as directory, patch('build.load', return_value=catalog), \
       patch.object(a, 'run', partial(a.run, request=request)), redirect_stdout(StringIO()):
   output = Path(directory) / 'report.json'
   checkpoint = output.with_suffix('.json.checkpoint')
   argv = ['check_public.py', '--output', str(output)]
   with patch.object(sys, 'argv', argv), self.assertRaises(KeyboardInterrupt):
    a.main()
   state = a.read_json(checkpoint)
   self.assertEqual([row['repo'] for row in state['rows']], ['example'])
   self.assertFalse(output.exists())
   with patch.object(sys, 'argv', argv + ['--resume']):
    a.main()
   self.assertFalse(checkpoint.exists())
   self.assertEqual([row['repository_status'] for row in a.read_json(output)['rows']], ['missing', 'missing'])
   self.assertEqual(len(calls), 3)

 def test_resume_rejects_changed_baseline_or_catalog(self):
  checkpoints = []
  request = MagicMock(return_value=('rate_limited', None))
  a.run(C, E, request=request, save=lambda state: checkpoints.append(copy.deepcopy(state)))
  state = checkpoints[-1]
  request.reset_mock()
  with self.assertRaisesRegex(ValueError, ' catalog and baseline'):
   a.run(C, {'evidence': [{'project_ids': ['example'], 'source_blob': SHA}]},
         request=request, resume=state)
  with self.assertRaisesRegex(ValueError, ' catalog and baseline'):
   a.run({'projects': [dict(P, website=None)]}, E, request=request, resume=state)
  request.assert_not_called()

 def test_github_rate_limit_headers(self):
  with patch.object(a.socket, 'getaddrinfo', return_value=[(2, 1, 6, '', ('8.8.8.8', 443))]), \
       patch.object(a.http.client, 'HTTPSConnection') as conn:
   response = conn.return_value.getresponse.return_value
   response.status = 403
   headers = {'X-RateLimit-Remaining': '0', 'X-RateLimit-Reset': '1796979600'}
   response.getheader.side_effect = headers.get
   url = 'https://api.github.com/repos/teamprotofelix/example'
   self.assertEqual(a.get(url, read_json=True), ('rate_limited', '2026-12-11T09:00:00+00:00'))
   headers.clear()
   headers['Retry-After'] = 'Fri, 11 Dec 2026 09:30:00 GMT'
   self.assertEqual(a.get(url, read_json=True), ('rate_limited', '2026-12-11T09:30:00+00:00'))
   headers['Retry-After'] = 'invalid'
   self.assertEqual(a.get(url, read_json=True), ('rate_limited', None))


if __name__=='__main__':unittest.main()
