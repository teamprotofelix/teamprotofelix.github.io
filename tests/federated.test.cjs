const {test}=require('node:test');
const assert=require('node:assert/strict');
const {matches}=require('../site/assets/federated.js');
const row={kind:'project',search:'시공간 spacetime 時空 physics ＡＩ',nodes:['project:lab']};
test('cross-language and NFKC matching',()=>{for(const q of ['시공간','SPACETIME','時空','ai physics','  '])assert.equal(matches(row,q,'all'),true);});
test('intersection of tokens, kind and graph node',()=>{assert.equal(matches(row,'AI unknown','all'),false);assert.equal(matches(row,'ai','question'),false);assert.equal(matches(row,'ai','all','domain:missing'),false);assert.equal(matches(row,'ai','project','project:lab'),true);});
