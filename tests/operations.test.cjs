const assert=require('node:assert/strict'),M=require('../dist/operations-model.js');
const s=M.seed(),m=M.metrics(s);
assert.deepEqual([m.reached,m.replied,m.booked,m.held,m.won,m.lost,m.open],[12,8,6,4,1,1,4]);
assert.equal(m.pipeline,108000);assert.equal(m.bookedValue,60000);assert.equal(m.winRate,.5);assert.equal(m.unknownAmounts,1);
assert.throws(()=>M.act(s,'CT-9','held'));assert.throws(()=>M.act(s,'CT-9','booked'));
assert.equal(M.act(s,'CT-9','reply'),true);assert.equal(M.act(s,'CT-9','reply'),false);
M.act(s,'CT-9','booked');M.act(s,'CT-9','held');assert.equal(M.metrics(s).held,5);assert.equal(M.metrics(s).reached,12);
assert.throws(()=>M.advance(s,'OP-1'));s.deals[0].problem='Synthetic confirmed problem';M.advance(s,'OP-1');assert.equal(s.deals[0].stage,'technical');
const a=M.metrics(s,'Technology'),b=M.metrics(s,'Services');assert.equal(a.reached+b.reached,12);assert.equal(a.pipeline+b.pipeline,M.metrics(s).pipeline);
const ids=new Set(s.companies.map(c=>c.id));for(const c of s.contacts){assert.ok(ids.has(c.companyId));assert.ok(c.email.endsWith('.example.com'));}
assert.equal(M.exports(s).contacts.length,12);assert.match(M.csv([{a:'x,"y',b:null}]),/"x,""y"/);
const empty=M.metrics({companies:[],contacts:[],deals:[],events:[],asOf:'2026-12-05'});assert.equal(empty.winRate,null);
console.log('PASS: shared scenario, deduplication, prerequisites, stage gates, filters, reserved emails and zero denominators');
