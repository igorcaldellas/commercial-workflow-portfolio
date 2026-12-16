(function(){
 'use strict';
 const en=document.documentElement.lang.startsWith('en'),t=(pt,eng)=>en?eng:pt;
 // Opt-in, session-local counters only. No network, identity, URL, message or persistent storage.
 const allowed=new Set(['project_opened','demo_started','demo_completed','github_clicked','contact_clicked']);
 let enabled=false;const counts={};
 function record(event){if(!enabled||!allowed.has(event))return;counts[event]=(counts[event]||0)+1;render();}
 function render(){const output=document.getElementById('usage-output');if(output)output.textContent=enabled?JSON.stringify(counts,null,2):t("Contagem desativada. Nenhum dado é enviado.","Counters disabled. No data is sent.");}
 window.PortfolioUsage={record};
 document.addEventListener('click',event=>{
  const link=event.target.closest('a');if(!link)return;
  if(link.hostname==='github.com')record('github_clicked');
  else if(link.protocol==='mailto:'||link.hostname.endsWith('linkedin.com'))record('contact_clicked');
  else if(link.dataset.usage==='project_opened')record('project_opened');
 });
 document.getElementById('usage-toggle')?.addEventListener('click',event=>{
  enabled=!enabled;for(const key of Object.keys(counts))delete counts[key];
  event.target.textContent=enabled?t("Desativar e limpar","Disable and clear"):t("Ativar contagem nesta aba","Enable counters in this tab");render();
 });render();
})();
