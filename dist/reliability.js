(function(root){
 'use strict';
 function initial(){return{processed:[],records:0,paused:false,pending:null,log:[]};}
 function apply(state,event){
  const s=JSON.parse(JSON.stringify(state));
  const note=text=>{s.log.push(text);return s;};
  if(event==='pause'){s.paused=true;return note('Resposta registrada na simulação. Prospecção permanece pausada.');}
  if(event==='recover'){
   if(!s.pending)return note('Nenhuma confirmação pendente.');
   s.processed.push(s.pending);s.pending=null;
   return note('Destino simulado consultado: registro já existe. Confirmação conciliada sem criar outro registro.');
  }
  if(!['create','duplicate','failure'].includes(event))throw Error('Unknown demo event');
  if(s.pending)return note('Resultado incerto: concilie o destino antes de repetir.');
  const id='DEMO-EVENT-01';
  if(s.processed.includes(id))return note('Mesmo evento identificado. Nenhum registro adicional criado.');
  if(event==='duplicate')return note('Registre primeiro o evento para testar sua repetição.');
  s.records++;
  if(event==='failure'){s.pending=id;return note('O destino simulado gravou o registro, mas a confirmação falhou. Repetição bloqueada até conciliação.');}
  s.processed.push(id);return note('Um registro fictício criado e confirmado.');
 }
 const api={initial,apply};
 if(typeof module==='object'&&module.exports)module.exports=api;
 root.ReliabilityDemo=api;
 if(typeof document==='undefined')return;
 let state=initial(),started=false,completed=false;
 function render(){
  document.getElementById('record-count').textContent=state.records;
  document.getElementById('pause-state').textContent=state.paused?'Pausada':'Sem resposta no cenário';
  document.getElementById('confirmation-state').textContent=state.pending?'Conciliação necessária':'Sem pendência';
  document.getElementById('demo-log').replaceChildren(...state.log.map(text=>{const li=document.createElement('li');li.textContent=text;return li;}));
 }
 document.querySelectorAll('[data-demo-event]').forEach(button=>button.addEventListener('click',()=>{
  const event=button.dataset.demoEvent;
  const pendingBefore=state.pending;
  state=event==='reset'?initial():apply(state,event);render();
  if(event==='reset'){started=false;completed=false;return;}
  if(!started){root.PortfolioUsage?.record('demo_started');started=true;}
  if(event==='recover'&&pendingBefore&&!state.pending&&!completed){root.PortfolioUsage?.record('demo_completed');completed=true;}
 }));
 render();
})(typeof globalThis==='object'?globalThis:this);
