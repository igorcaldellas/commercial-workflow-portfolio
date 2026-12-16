const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const pairs=[['index.html','pt.html'],['operations.html','operations-pt.html'],['intelligence-en.html','intelligence.html'],['applied-en.html','applied.html']];
for(const [en,pt] of pairs){
 for(const [file,lang] of [[en,'en'],[pt,'pt-BR']]){
  const html=fs.readFileSync('dist/'+file,'utf8');
  assert.ok(html.includes('<html lang="'+lang+'"'));
  assert.equal((html.match(/class="language-switch"/g)||[]).length,1);
  for(const target of [en,pt])assert.ok(html.includes('data-language-switch href="'+target+'"'));
  assert.ok(html.includes('href="'+file+'" lang="'+lang+'" hreflang="'+lang+'" aria-label="'+(lang==='en'?'English':'Português')+'" aria-current="page"'));
  assert.ok(html.includes('hreflang="x-default" href="'+en+'"'));
 }
}
// English pages stay in English when navigating to another project.
const home=fs.readFileSync('dist/index.html','utf8');
assert.ok(home.includes('href="applied-en.html"'));assert.ok(home.includes('href="intelligence-en.html"'));
assert.ok(!home.includes('href="applied.html"'));assert.ok(!home.includes('href="intelligence.html"'));
const {initial,apply}=require('../dist/reliability.js');
let s=apply(initial(),'failure','en');s=apply(s,'pause','en');s=apply(s,'recover','en');
assert.equal(s.records,1);assert.equal(s.paused,true);assert.equal(s.pending,null);
assert.ok(s.log.every(x=>typeof x==='string'&&x.length));assert.match(s.log.at(-1),/without creating another record/);
// Exercise both consultative controls and preserve static unknowns and restrictions.
for(const lang of ['en','pt-BR']){
 const handlers={},nodes={};
 function node(){return{textContent:'',children:[],setAttribute(){},replaceChildren(){this.children=[];},append(...items){this.children.push(...items);},addEventListener(type,fn){this[type]=fn;}};}
 for(const id of ['consultative-first','consultative-reviewed','consultative-result'])nodes[id]=node();
 const doc={documentElement:{lang},getElementById:id=>nodes[id],createElement:()=>node()};
 vm.runInNewContext(fs.readFileSync('dist/consultative.js','utf8'),{document:doc});
 nodes['consultative-reviewed'].click();const advanced=nodes['consultative-result'].children.map(x=>x.textContent).join(' ');
 assert.match(advanced,lang==='en'?/Reuse the existing task without creating a proposal/:/Reaproveitar a tarefa existente, sem criar proposta/);
 nodes['consultative-first'].click();assert.match(nodes['consultative-result'].children[0].textContent,lang==='en'?/Introduce and discover/:/Apresentar e descobrir/);
}
console.log('PASS: eight localized routes, language links, English recovery and bilingual consultative controls');
