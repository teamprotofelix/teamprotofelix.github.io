const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../site/assets/frontier.js'),'utf8');
function harness({url='https://example.test/',lang='ko',stored='en',deny=false}={}){
 const u=new URL(url),calls=[],attrs={},links=['ko','en','ja'].map(language=>({dataset:{language},setAttribute(k,v){attrs[language]=v}}));
 const storage={getItem(){if(deny)throw new Error('denied');return stored},setItem(k,v){calls.push(['store',k,v])}};
 const document={documentElement:{lang},getElementById(id){return id==='frontier-messages'?{textContent:'{"문서 근거":"Documentary evidence"}'}:null},querySelectorAll(){return links},querySelector(){return null}};
 const window={addEventListener(){}};const location={href:u.href,pathname:u.pathname,search:u.search,hash:u.hash,replace(v){calls.push(['replace',v])}};
 vm.runInNewContext(source,{document,window,location,localStorage:storage,URL,Object,JSON});return {calls,attrs,window};
}
test('root honors stored language and preserves deep link',()=>{let h=harness({url:'https://example.test/#atlas'});assert.deepEqual(h.calls,[['replace','https://example.test/index.en.html#atlas']]);assert.equal(h.attrs.ja,'index.ja.html#atlas')});
test('explicit language path overrides saved preference',()=>{let h=harness({url:'https://example.test/index.ja.html',lang:'ja',stored:'en'});assert.deepEqual(h.calls,[['store','tpf-language','ja']])});
test('invalid or prototype preference cannot redirect',()=>{let h=harness({stored:'__proto__'});assert.deepEqual(h.calls,[['store','tpf-language','ko']])});
test('denied storage keeps locale and localized messages working',()=>{let h=harness({deny:true});assert.deepEqual(h.calls,[]);assert.equal(h.window.tpfT('문서 근거'),'Documentary evidence');assert.equal(h.window.tpfT('missing'),'missing')});
