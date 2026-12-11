const {test}=require('node:test');const assert=require('node:assert/strict');
const {matches}=require('../site/assets/evolution.js');
test('multilingual search and status intersection',()=>{
 assert(matches('기호 Symbolic 記号','proposed','symbolic 記号','all'));
 assert(matches('기호 Symbolic 記号','documented','기호','documented'));
 assert(!matches('기호 Symbolic 記号','proposed','기호','documented'));
 assert(!matches('기호 Symbolic 記号','proposed','symbolic absent','all'));
});
test('normalization, empty query and spaces',()=>{
 assert(matches('ＡＩ 研究','limitation',' ai   研究 ','limitation'));
 assert(matches('anything','documented','','all'));
 assert(!matches('anything','documented','','proposed'));
});
