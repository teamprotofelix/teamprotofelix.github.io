const {test}=require('node:test'), assert=require('node:assert/strict'), vm=require('node:vm'), fs=require('node:fs'), path=require('node:path');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('recovery only executes after click and targets exact HQ worker/cache',async()=>{
 const scope='https://example.test/',script=scope+'sw.js',calls=[];let click;
 const button={disabled:true,addEventListener(n,fn){click=fn}}, state={};
 const reg=(scope,scriptURL,name)=>({scope,active:{scriptURL},unregister:async()=>{calls.push(name);return true;}});
 const regs=[reg(scope,script,'HQ'),reg(scope+'other/',scope+'other/sw.js','other'),reg(scope,'https://example.test/not-hq.js','different')];
 const caches={keys:async()=>['tpf-hq:'+scope+':old','other-cache','tpf-hq:'+scope+'other/:old'],delete:async k=>calls.push(k)};
 vm.runInNewContext(read('site/recovery.js'),{document:{querySelector:s=>s==='#recover'?button:state},window:{isSecureContext:true,caches},navigator:{serviceWorker:{getRegistrations:async()=>regs}},caches,URL,location:{href:scope+'recovery.html'}});
 assert.equal(button.disabled,false);assert.deepEqual(calls,[]);await click();assert.deepEqual(calls,['HQ','tpf-hq:'+scope+':old']);assert.match(state.textContent,/초기화 요청 완료/);
});
test('retirement unregisters its own scope and never intercepts requests',async()=>{
 const events={},calls=[],scope='https://example.test/';let promise;
 const self={registration:{scope,unregister:async()=>calls.push('unregister')},skipWaiting:async()=>calls.push('skip'),addEventListener:(n,f)=>events[n]=f};
 vm.runInNewContext(read('tools/retire_worker.js'),{self,caches:{keys:async()=>['tpf-hq:'+scope+':old','other-cache'],delete:async k=>calls.push(k)}});
 assert.equal(events.fetch,undefined);events.install({waitUntil:p=>promise=p});await promise;events.activate({waitUntil:p=>promise=p});await promise;assert.deepEqual(calls,['skip','tpf-hq:'+scope+':old','unregister']);
});
