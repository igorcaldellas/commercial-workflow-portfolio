const assert=require('node:assert/strict');
const {initial,apply}=require('../dist/reliability.js');
let s=apply(initial(),'create');s=apply(s,'duplicate');assert.equal(s.records,1);
s=apply(initial(),'failure');assert.equal(s.records,1);assert.ok(s.pending);
s=apply(s,'create');assert.equal(s.records,1);assert.ok(s.pending);
s=apply(s,'pause');s=apply(s,'recover');assert.equal(s.records,1);assert.equal(s.pending,null);assert.equal(s.paused,true);
s=apply(s,'duplicate');assert.equal(s.records,1);assert.equal(s.paused,true);
assert.equal(initial().records,0);assert.throws(()=>apply(initial(),'send'));
console.log('PASS: duplicate event, uncertain write, reconciliation and preserved pause; no external effects');
