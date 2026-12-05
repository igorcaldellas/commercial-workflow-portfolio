const fs=require('node:fs'),assert=require('node:assert/strict');
const s=JSON.parse(fs.readFileSync('examples/reporting/scenario.json','utf8'));
assert.equal(s.synthetic,true);assert.deepEqual([s.companies.length,s.contacts.length,s.deals.length],[30,120,50]);
assert.equal(new Set(s.contacts.map(c=>c.Email)).size,120);assert.equal(new Set(s.companies.map(c=>c.domain)).size,30);assert.equal(new Set(s.deals.map(d=>d.name)).size,50);
const cs=new Set(s.companies.map(c=>c.id));for(const d of s.deals){assert.ok(cs.has(d.companyId));assert.ok(/^CT-\d+$/.test(d.contactId));assert.ok(d.amount===null||d.amount>=0);assert.match(d.closeDate,/^\d{4}-\d{2}-\d{2}$/);}
for(const c of s.contacts)assert.ok(c.Email.endsWith('.example.com'));
const counts={};for(const d of s.deals)counts[d.hubspotStage]=(counts[d.hubspotStage]||0)+1;
assert.deepEqual(Object.values(counts).sort((a,b)=>a-b),[4,6,6,8,8,8,10]);assert.equal(counts['Closed won'],8);assert.equal(counts['Closed lost'],6);
for(const p of ['examples/reporting/scenario.json','examples/reporting/contacts-companies.csv','examples/reporting/new-deals.csv'])assert.equal(/krelixir|equifax|supabase|ghp_|sk-proj-|pat-na1-/i.test(fs.readFileSync(p,'utf8')),false);
console.log('PASS: reporting cohort, unique identifiers, links, stage distribution, synthetic domains and privacy markers');
