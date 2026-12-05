/* Independent synthetic scenario. No network, account access or real records. */
(function(root){
 const asOf='2026-12-05';
 const stages=['discovery','technical','proposal','won','lost'];
 function seed(){
  const names=['Aurora Demo','Horizonte Demo','Vértice Demo','Nexo Demo','Prisma Demo','Atlas Demo'];
  const companies=names.map((name,i)=>({id:'CO-'+(i+1),name,domain:'company'+(i+1)+'.example.com',segment:i%2?'Services':'Technology'}));
  const contacts=Array.from({length:12},(_,i)=>({id:'CT-'+(i+1),companyId:companies[Math.floor(i/2)].id,name:'Demo Contact '+(i+1),email:'contact'+(i+1)+'@company'+(Math.floor(i/2)+1)+'.example.com',role:i%2?'Technical sponsor':'Business sponsor',status:i<8?'replied':'active',owner:'Demo Sales'}));
  const deals=Array.from({length:6},(_,i)=>({id:'OP-'+(i+1),companyId:companies[i].id,contactId:contacts[i*2].id,name:companies[i].name+' — Data platform',stage:stages[[0,1,2,3,4,0][i]],amount:i===5?null:[24000,36000,48000,60000,30000][i],problem:i===0?'':'Unify commercial reporting',owner:i===1?'':'Demo Sales',nextStep:i===2?'':'Review scope with sponsor',due:'2026-12-04',opened:'2026-11-01',closed:i===3||i===4?'2026-12-01':null}));
  const events=contacts.flatMap((c,i)=>[{id:'EV-touch-'+c.id,contactId:c.id,type:'outreach',at:'2026-11-20',channel:i%2?'Email':'LinkedIn'},...(i<8?[{id:'EV-reply-'+c.id,contactId:c.id,type:'reply',at:'2026-11-23',channel:i%2?'Email':'LinkedIn',evidence:'Synthetic reply: interested in understanding the approach.'}]:[]),...(i<6?[{id:'EV-book-'+c.id,contactId:c.id,type:'booked',at:'2026-11-24',channel:'Calendar'}]:[]),...(i<4?[{id:'EV-held-'+c.id,contactId:c.id,type:'held',at:'2026-11-27',channel:'Calendar'}]:[])]);
  return {version:1,asOf,companies,contacts,deals,events};
 }
 function metrics(s,segment='all'){
  const ids=new Set(s.companies.filter(c=>segment==='all'||c.segment===segment).map(c=>c.id));
  const contacts=s.contacts.filter(c=>ids.has(c.companyId)),cs=new Set(contacts.map(c=>c.id)),events=s.events.filter(e=>cs.has(e.contactId)),deals=s.deals.filter(d=>ids.has(d.companyId));
  const count=t=>new Set(events.filter(e=>e.type===t).map(e=>e.contactId)).size;
  const won=deals.filter(d=>d.stage==='won'),lost=deals.filter(d=>d.stage==='lost'),open=deals.filter(d=>!['won','lost'].includes(d.stage));
  const quality=issues(s).filter(x=>ids.has(x.companyId));
  return {reached:count('outreach'),replied:count('reply'),booked:count('booked'),held:count('held'),activities:events.length,won:won.length,lost:lost.length,open:open.length,winRate:won.length+lost.length?won.length/(won.length+lost.length):null,bookedValue:won.reduce((a,d)=>a+(d.amount||0),0),pipeline:open.reduce((a,d)=>a+(d.amount||0),0),unknownAmounts:open.filter(d=>d.amount===null).length,issues:quality.length,deals,contacts,events};
 }
 function issues(s){return s.deals.filter(d=>!['won','lost'].includes(d.stage)).flatMap(d=>[
  ...(!d.owner?[{dealId:d.id,companyId:d.companyId,code:'owner'}]:[]),
  ...(!d.nextStep?[{dealId:d.id,companyId:d.companyId,code:'nextStep'}]:[]),
  ...(d.amount===null?[{dealId:d.id,companyId:d.companyId,code:'amount'}]:[]),
  ...(d.due<s.asOf?[{dealId:d.id,companyId:d.companyId,code:'overdue'}]:[])
 ]);}
 function act(s,id,type){
  const c=s.contacts.find(c=>c.id===id);if(!c)throw Error('Unknown contact');
  const eventId='SIM-'+id+'-'+type;if(s.events.some(e=>e.id===eventId||e.contactId===id&&e.type===type))return false;
  if(type==='held'&&!s.events.some(e=>e.contactId===id&&e.type==='booked'))throw Error('Book the meeting first');
  if(type==='booked'&&!s.events.some(e=>e.contactId===id&&e.type==='reply'))throw Error('Record a reply first');
  if(!['reply','booked','held'].includes(type))throw Error('Invalid event');
  s.events.push({id:eventId,contactId:id,type,at:s.asOf,channel:'Simulation',evidence:'Manual synthetic simulation'});c.status=type==='reply'?'replied':type;return true;
 }
 function advance(s,id){const d=s.deals.find(d=>d.id===id);if(!d)throw Error('Unknown opportunity');if(!d.problem||!d.owner||!d.nextStep)throw Error('Confirm problem, owner and next step');const i=stages.indexOf(d.stage);if(i<0||i>=3)throw Error('Closed opportunity');d.stage=stages[i+1];if(d.stage==='won')d.closed=s.asOf;}
 function csv(rows){if(!rows.length)return '';const keys=Object.keys(rows[0]);return [keys,...rows.map(r=>keys.map(k=>r[k]??''))].map(r=>r.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(',')).join('\r\n');}
 function exports(s){return {
  companies:s.companies.map(c=>({'Company name':c.name,'Company domain name':c.domain})),
  contacts:s.contacts.map(c=>({'Email':c.email,'First name':c.name,'Job title':c.role,'Company domain name':s.companies.find(x=>x.id===c.companyId).domain})),
  deals:s.deals.map(d=>({'Deal name':d.name,'Amount':d.amount??'','Pipeline':'Sales Pipeline','Deal stage':({discovery:'Appointment scheduled',technical:'Qualified to buy',proposal:'Presentation scheduled',won:'Closed won',lost:'Closed lost'})[d.stage],'Contact email':s.contacts.find(c=>c.id===d.contactId).email,'Company domain name':s.companies.find(c=>c.id===d.companyId).domain}))
 };}
 const api={seed,metrics,issues,act,advance,csv,exports};if(typeof module!=='undefined')module.exports=api;root.OperationsModel=api;
})(typeof globalThis!=='undefined'?globalThis:this);
