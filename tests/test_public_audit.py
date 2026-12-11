import unittest,sys,copy,json,socket
from pathlib import Path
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
if __name__=='__main__':unittest.main()
