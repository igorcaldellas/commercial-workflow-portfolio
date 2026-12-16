const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root='projects/commercial-intelligence';
const w=JSON.parse(fs.readFileSync(root+'/n8n/commercial-intelligence.json','utf8'));
assert.equal(w.active,false);assert.deepEqual(w.nodes.map(n=>n.type),['n8n-nodes-base.manualTrigger','n8n-nodes-base.httpRequest','n8n-nodes-base.code']);
assert.equal(w.nodes[1].parameters.url,'http://127.0.0.1:8766/run');
assert.equal(w.nodes.some(n=>n.credentials),false);
assert.equal(w.connections['Run manually'].main[0][0].node,'Run local Python ETL');
assert.equal(w.connections['Run local Python ETL'].main[0][0].node,'Check safety and report');
const metrics=JSON.parse(fs.readFileSync(root+'/output/metrics.json','utf8'));
const efficiency=JSON.parse(fs.readFileSync(root+'/output/efficiency.json','utf8'));
const session=JSON.parse(fs.readFileSync(root+'/output/session-demo.json','utf8'));
const consultative=JSON.parse(fs.readFileSync(root+'/output/consultative-demo.json','utf8'));
const code=new Function('$input',w.nodes[2].parameters.jsCode);
assert.equal(code({first:()=>({json:{ok:true,consultative,metrics,efficiency,session}})})[0].json.status,'ready');
assert.throws(()=>code({first:()=>({json:{ok:true,consultative,metrics:{...metrics,messages_sent:1},efficiency,session}})}),/gate/);
assert.throws(()=>code({first:()=>({json:{ok:true,consultative,metrics,efficiency:{...efficiency,may_send:true},session}})}),/gate/);
assert.throws(()=>code({first:()=>({json:{ok:true,consultative,metrics,efficiency:{...efficiency,input_rows:999},session}})}),/gate/);
assert.deepEqual(efficiency.counts,{review:4,preserve_pause:1,reuse_demo_review:116});
const model=JSON.parse(fs.readFileSync(root+'/powerbi/CommercialIntelligence.SemanticModel/model.bim','utf8')).model;
assert.equal(model.tables.length,7);assert.equal(model.relationships.length,6);
for(const r of model.relationships){for(const [t,c] of [[r.fromTable,r.fromColumn],[r.toTable,r.toColumn]])assert.ok(model.tables.find(x=>x.name===t).columns.some(x=>x.name===c));}
const measures=model.tables.flatMap(t=>t.measures||[]);assert.equal(measures.length,14);
assert.match(measures.find(m=>m.name==='Win Rate').expression,/\[Won\] \+ \[Lost\]/);
for(const table of model.tables){assert.equal(table.partitions[0].source.type,'m');assert.ok(!JSON.stringify(table).includes('File.Contents'));}
assert.throws(()=>code({first:()=>({json:{ok:true,consultative,metrics,efficiency,session:{...session,may_send:true}}})}),/Session safety/);
assert.throws(()=>code({first:()=>({json:{ok:true,consultative,metrics,efficiency,session:{...session,summary:{...session.summary,omitted:0}}}})}),/Session reconciliation/);
const missingUrgency=JSON.parse(JSON.stringify(session));missingUrgency.packet.urgent_pauses=[];
assert.throws(()=>code({first:()=>({json:{ok:true,consultative,metrics,efficiency,session:missingUrgency}})}),/Session coverage/);
const probe=JSON.parse(fs.readFileSync(root+'/n8n/safe-error-probe.json','utf8'));
assert.equal(probe.active,false);assert.deepEqual(probe.nodes.map(n=>n.type),['n8n-nodes-base.webhook','n8n-nodes-base.stopAndError']);
assert.equal(probe.nodes.some(n=>n.credentials),false);
const forbidden=/krelixir|\bKRE\b|equifax|fortbras|supabase|ghp_[\w]+|sk-proj-|pat-na1-|C:\\Users\\|"credentials"/i;
function walk(p){for(const entry of fs.readdirSync(p,{withFileTypes:true})){if(entry.name==='__pycache__'||entry.name.endsWith('.sqlite'))continue;const file=path.join(p,entry.name);if(entry.isDirectory())walk(file);else {assert.ok(!/\.env|\.dpapi|\.log$/.test(entry.name));assert.equal(forbidden.test(fs.readFileSync(file,'utf8')),false,`Private marker in ${file}`);}}}
walk(root);
const errorWorkflow=JSON.parse(fs.readFileSync(root+'/n8n/safe-error-handler.json','utf8'));
assert.equal(errorWorkflow.active,false);
assert.equal(errorWorkflow.nodes[0].type,'n8n-nodes-base.errorTrigger');
const errorCode=new Function('$input',errorWorkflow.nodes[1].parameters.jsCode);
const safe=errorCode({first:()=>({json:{workflow:{id:'fictional-workflow'},execution:{id:'fictional-execution',error:{message:'private fictional error body'}}}})})[0].json;
assert.equal(safe.execution_id,'fictional-execution');assert.equal(safe.retry_automatically,false);
assert.equal(safe.messages_sent,0);assert.equal(JSON.stringify(safe).includes('private fictional error body'),false);
console.log('PASS: n8n graph and safety code, BI references and measures, synthetic public project scan');

assert.throws(()=>code({first:()=>({json:{ok:true,metrics,efficiency,session,consultative:{...consultative,writes:1}}})}),/Consultative safety/);
