// Unit tests of the generated worker in an isolated mocked ServiceWorkerGlobalScope.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const script=fs.readFileSync(path.join(__dirname,'../dist/sw.js'),'utf8');
function harness({fail=false,scope='https://example.test/'}={}) {
 const handlers={}, stores=new Map(),calls=[];let claimed=false,skipped=false;
 const caches={async open(key){if(!stores.has(key))stores.set(key,new Map());const m=stores.get(key);return {async addAll(reqs){if(fail)throw new Error('offline');for(const r of reqs)m.set(r.url,new Response('cached:'+r.url));},async match(key){return m.get(key);}}},async keys(){return [...stores.keys()]},async delete(key){return stores.delete(key)}};
 const self={registration:{scope},clients:{async claim(){claimed=true}},async skipWaiting(){skipped=true},addEventListener(name,cb){handlers[name]=cb}};
 vm.runInNewContext(script,{self,caches,URL,Request,fetch:async r=>{calls.push(r.url);return new Response('network')} });
 const life=async(name,data)=>{let p;handlers[name]({data,waitUntil(v){p=v}});await p};
 const request=async(url,mode='cors',method='GET',range=false)=>{let p;handlers.fetch({request:{url,mode,method,headers:new Headers(range?{Range:'bytes=0-1'}:{})},respondWith(v){p=v}});return p?await p:undefined};
 return {stores,calls,life,request,get claimed(){return claimed},get skipped(){return skipped}};
}
test('install caches only a complete allowlist; no automatic skipWaiting',async()=>{let h=harness();await h.life('install');assert.equal(h.stores.size,1);const m=[...h.stores.values()][0];assert(m.has('https://example.test/index.html'));assert(m.has('https://example.test/catalog.json'));assert(!m.has('https://example.test/other-project/'));assert.equal(h.skipped,false);assert.equal(h.calls.length,0)});
test('failed precache removes incomplete cache and rejects installation',async()=>{let h=harness({fail:true});await assert.rejects(h.life('install'),/offline/);assert.equal(h.stores.size,0)});
test('activation removes only prior HQ scope cache, preserves unrelated caches',async()=>{let h=harness();await h.life('install');let current=[...h.stores.keys()][0];h.stores.set('tpf-hq:https://example.test/:old',new Map());h.stores.set('other-project-cache',new Map());h.stores.set('tpf-hq:https://example.test/other/:old',new Map());await h.life('activate');assert.deepEqual([...h.stores.keys()],[current,'other-project-cache','tpf-hq:https://example.test/other/:old']);assert(h.claimed)});
test('offline cached navigation and assets; no interception of other sites/routes or writes',async()=>{let h=harness();await h.life('install');assert.equal(await(await h.request('https://example.test/?x=1','navigate')).text(),'cached:https://example.test/index.html');assert.equal(await(await h.request('https://example.test/catalog.csv')).text(),'cached:https://example.test/catalog.csv');for(const [url,mode,method,range] of [['https://example.test/other-project/','navigate'],['https://elsewhere.test/index.html','navigate'],['https://example.test/index.html','cors','POST'],['https://example.test/catalog.csv','cors','GET',true],['https://example.test/catalog.csv?unknown=1','cors']])assert.equal(await h.request(url,mode,method,range),undefined);assert.equal(h.calls.length,0)});
test('cache miss uses network without adding unknown content',async()=>{let h=harness();await h.life('install');const m=[...h.stores.values()][0];m.delete('https://example.test/catalog.csv');assert.equal(await(await h.request('https://example.test/catalog.csv')).text(),'network');assert(!m.has('https://example.test/catalog.csv'))});
test('explicit update only and nested scope URLs',async()=>{let h=harness({scope:'https://example.test/hq/'});await h.life('install');await h.life('message','wrong');assert(!h.skipped);await h.life('message','TPF_ACTIVATE_UPDATE');assert(h.skipped);assert.equal(await(await h.request('https://example.test/hq/','navigate')).text(),'cached:https://example.test/hq/index.html');assert.equal(await h.request('https://example.test/','navigate'),undefined)});
