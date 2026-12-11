const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
test('three language pages cached; unrelated project and recovery bypassed',async()=>{
 const source=fs.readFileSync(path.join(__dirname,'../dist/sw.js'),'utf8'),handlers={},cache=new Map();
 const caches={async open(){return {async addAll(reqs){for(const r of reqs)cache.set(r.url,new Response(r.url))},async match(k){return cache.get(k)}}}};
 const self={registration:{scope:'https://example.test/'},addEventListener(n,f){handlers[n]=f}};
 vm.runInNewContext(source,{self,caches,URL,Request,fetch:()=>{throw Error('unexpected network')}});
 let p;handlers.install({waitUntil(v){p=v}});await p;
 for(const name of ['index.html','index.en.html','index.ja.html']){
  const url='https://example.test/'+name;assert(cache.has(url));let response;handlers.fetch({request:{url,mode:'navigate',method:'GET',headers:new Headers()},respondWith(v){response=v}});assert.equal(await(await response).text(),url);
 }
 for(const name of ['other-project/','recovery.html']){let called=false;handlers.fetch({request:{url:'https://example.test/'+name,mode:'navigate',method:'GET',headers:new Headers()},respondWith(){called=true}});assert(!called)}
});
