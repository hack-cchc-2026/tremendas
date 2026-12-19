// Workflow demo: observe -> detect -> assign -> track -> verify. Stored in this browser.
const restrictionStorage='nexo-restrictions-v1';
let flow;try{flow=JSON.parse(localStorage.getItem(restrictionStorage))}catch{}
if(!flow||!Array.isArray(flow.tasks))flow={stock:{quantity:400,daily:80,lead:4,reserve:1},tasks:[],events:[]};
const persistFlow=()=>localStorage.setItem(restrictionStorage,JSON.stringify(flow));
const ownerName={cost:'Costos / bodega',plan:'Planificación',prev:'Prevención',admin:'Administrador'};
const stateNames={open:'Por atender',working:'En gestión',verify:'Por verificar',closed:'Liberada'};
const stateTone={open:'warn',working:'info',verify:'info',closed:'success'};
const fmtDate=iso=>new Date(iso).toLocaleString('es-CL',{timeZone:'America/Santiago',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
const stamp=()=>new Date().toISOString();
const nextDue=()=>new Date(Date.now()+24*60*60*1000).toISOString();
let restrictionFilter='all';
function journal(text,key){flow.events.unshift({date:stamp(),text,key});flow.events=flow.events.slice(0,150)}
function createTask(t){flow.tasks.push({...t,state:'open',created:stamp(),due:nextDue(),note:'',finished:null});journal('Restricción detectada y asignada a '+ownerName[t.owner]+': '+t.title,t.key)}
function scanRestrictions(){
  // Stable keys prevent duplicate tasks after refresh and role switching.
  let stock=NexoRules.stockRisk(flow.stock);
  const existing=flow.tasks.find(t=>t.kind==='stock'&&t.state!=='closed');
  if(stock?.risk&&!existing){
    const key=flow.tasks.some(t=>t.key==='stock-cement')?'stock-cement-'+Date.now():'stock-cement';
    createTask({key,kind:'stock',stage:'E',source:'Control de bodega · cemento',title:'Riesgo de faltante de cemento',owner:'cost',priority:stock.gap>0?'Alta':'Media',rule:'Confirmar reposición con bodega o proveedor; reservar el material para Estructura.',evidence:'Stock '+flow.stock.quantity+' sacos; consumo '+flow.stock.daily+' sacos/día; reposición '+flow.stock.lead+' días. Objetivo '+stock.target+' sacos.'});
  }
  let activeStock=flow.tasks.find(t=>t.kind==='stock'&&t.state!=='closed');
  if(stock?.risk&&activeStock){
    activeStock.evidence='Stock '+flow.stock.quantity+' sacos; consumo '+flow.stock.daily+' sacos/día; reposición '+flow.stock.lead+' días. Faltante detectado: '+stock.shortfall+' sacos para alcanzar el objetivo.';
    activeStock.priority=stock.gap>0?'Alta':'Media';activeStock.manualVerification=false;
    if(activeStock.state==='verify'){activeStock.state='working';journal('Verificación rechazada por regla: el riesgo de stock volvió a aparecer.',activeStock.key)}
  }
  if(stock&&!stock.risk&&activeStock&&activeStock.state!=='verify'&&!activeStock.manualVerification){
    activeStock.state='verify';activeStock.note='Cobertura actualizada: '+stock.coverage.toFixed(1)+' días.';journal('Stock suficiente según regla. Se solicita verificar liberación.',activeStock.key);
  }
  for(const r of reports){
    const t=NexoRules.fromReport(r,stages);
    if(t&&!flow.tasks.some(x=>x.key===t.key))createTask(t);
  }
  persistFlow();
}
const relevant=()=>flow.tasks.filter(t=>mode==='admin'||mode==='plan'||t.owner===mode);
const openRestrictions=()=>flow.tasks.filter(t=>t.state!=='closed');
function actionAllowed(t){return mode==='admin'||t.owner===mode}
function changeRestriction(key,action){
  const t=flow.tasks.find(t=>t.key===key);if(!t||!actionAllowed(t))return;
  const stock=NexoRules.stockRisk(flow.stock);
  if(action==='take'&&t.state==='open'){t.state='working';journal(ownerName[mode]+' inició la gestión de '+t.title,key)}
  else if(action==='verify'&&['open','working'].includes(t.state)){
    if(t.kind==='stock'&&stock?.risk){notify('El stock aún es insuficiente. Actualiza la disponibilidad antes de verificar.');return}
    let input=document.getElementById('evidence-'+key);if(!input||!input.value.trim()){notify('Registra la evidencia de la acción realizada.');input?.focus();return}
    t.note=input.value.trim();t.state='verify';journal('Evidencia registrada por '+ownerName[mode]+'. Pendiente verificación.',key)
  }else if(action==='close'&&t.state==='verify'){
    if(t.kind==='stock'&&(!stock||stock.risk)){notify('No se puede liberar: la cobertura es insuficiente.');return}
    if(!t.note){notify('Falta evidencia de resolución.');return}
    t.state='closed';t.finished=stamp();journal(ownerName[mode]+' confirmó la liberación de '+t.title,key)
  }else if(action==='reopen'&&t.state==='verify'){t.state='working';t.manualVerification=true;journal(ownerName[mode]+' solicitó continuar la gestión.',key)}
  else return;
  persistFlow();render();notify('Restricción actualizada.');
}
function updateStock(e){
 e.preventDefault();
 let values={quantity:Number($('#stockqty').value),daily:Number($('#stockdaily').value),lead:Number($('#stocklead').value),reserve:Number($('#stockreserve').value)};
 if(!NexoRules.stockRisk(values)){notify('Revisa los valores.');return}
 flow.stock=values;journal('Inventario actualizado en la demostración: '+values.quantity+' sacos.','stock');scanRestrictions();render();notify('Stock actualizado y reglas ejecutadas.');
}
function simulateShortage(){flow.stock={quantity:240,daily:80,lead:4,reserve:1};journal('Escenario ficticio iniciado: stock reducido a 240 sacos.','stock');scanRestrictions();render();notify('Escenario de faltante ejecutado.')}
function simulateDelivery(){const r=NexoRules.stockRisk(flow.stock);if(!r)return;let added=r.shortfall;if(!added){notify('La cobertura ya cumple el objetivo.');return} flow.stock.quantity+=added;journal('Recepción ficticia registrada: '+added+' sacos.','stock');scanRestrictions();render();notify('Recepción simulada registrada. Verifica la liberación.')}
function filterRestriction(v){restrictionFilter=v;render()}
function restrictionCard(t){
 let overdue=t.state!=='closed'&&Date.now()>Date.parse(t.due);
 let actions='';
 if(actionAllowed(t)){
   if(t.state==='open')actions='<button class="secondary" onclick="changeRestriction(\''+t.key+'\',\'take\')">Iniciar gestión</button>';
   if(t.state==='working'||t.state==='open')actions+=(t.kind==='stock'&&NexoRules.stockRisk(flow.stock)?.risk?'':'<label class="field restriction-evidence">Evidencia de resolución<textarea id="evidence-'+t.key+'" placeholder="Describe la acción realizada y la comprobación"></textarea></label><button onclick="changeRestriction(\''+t.key+'\',\'verify\')">Solicitar verificación</button>');
   if(t.state==='verify')actions='<button onclick="changeRestriction(\''+t.key+'\',\'close\')">Confirmar liberación</button><button class="ghost" onclick="changeRestriction(\''+t.key+'\',\'reopen\')">Devolver a gestión</button>';
 }
 return '<article class="restriction-card"><div class="row"><strong>'+esc(t.title)+'</strong>'+badge(stateNames[t.state],stateTone[t.state])+'</div><div class="r-meta">'+esc(t.source)+' · '+esc(stage(t.stage).name)+' · '+badge(t.priority,t.priority==='Alta'?'danger':'neutral')+'</div><p class="r-evidence"><b>Condición detectada:</b> '+esc(t.evidence)+'</p><div class="r-action"><small>Acción asignada</small><b>'+esc(t.rule)+'</b><span>Responsable: '+ownerName[t.owner]+' · Plazo de seguimiento: '+fmtDate(t.due)+(overdue?' · Vencido':'')+'</span></div>'+(t.note?'<p class="r-note"><b>Evidencia:</b> '+esc(t.note)+'</p>':'')+(actions?'<div class="r-actions">'+actions+'</div>':'')+(t.finished?'<small>Liberación confirmada: '+fmtDate(t.finished)+'</small>':'')+'</article>';
}
function stockPanel(){
 let s=flow.stock,r=NexoRules.stockRisk(s);
 if(!r)return '';
 let num=v=>v.toLocaleString('es-CL',{maximumFractionDigits:1});
 return '<section class="panel"><div class="sectionhead"><h2>Bodega · cemento para Estructura</h2>'+badge(r.risk?'Riesgo de faltante':'Cobertura suficiente',r.risk?'warn':'success')+'</div><div class="stock-grid"><div class="stock-metric"><small>Stock físico</small><b>'+num(s.quantity)+' sacos</b></div><div class="stock-metric"><small>Cobertura</small><b>'+num(r.coverage)+' días</b></div><div class="stock-metric"><small>Plazo de reposición</small><b>'+num(s.lead)+' días</b></div><div class="stock-metric"><small>Reposición requerida</small><b>'+num(r.shortfall)+' sacos</b></div></div><div class="stock-compare"><span>Stock disponible</span><div class="stock-bar"><div style="width:'+Math.min(100,s.quantity/Math.max(1,r.target)*100)+'%;background:'+(r.risk?'#cf8b35':'#087e79')+'"></div></div><strong>'+num(s.quantity)+' / '+num(r.target)+' sacos</strong></div><div class="callout '+(r.risk?'warning':'')+'"><b>'+(r.gap>0?'Interrupción potencial de '+num(r.gap)+' día(s) antes de la reposición.':r.risk?'El margen de seguridad es insuficiente.':'Sin faltante según los datos actuales.')+'</b> Cálculo de demostración: demanda constante, sin otros ingresos y plazo de entrega fijo. No es una predicción validada.</div><details class="stock-details"><summary>Modificar variables del escenario</summary><form class="formgrid" id="stockForm"><label class="field">Stock (sacos)<input type="number" id="stockqty" min="0" step="1" value="'+s.quantity+'" required></label><label class="field">Consumo diario (sacos/día)<input type="number" id="stockdaily" min="1" step="1" value="'+s.daily+'" required></label><label class="field">Plazo de reposición (días)<input type="number" id="stocklead" min="0" step="1" value="'+s.lead+'" required></label><label class="field">Reserva (días)<input type="number" id="stockreserve" min="0" step="1" value="'+s.reserve+'" required></label><button type="submit">Actualizar y analizar stock</button></form></details><div class="r-actions"><button class="secondary" onclick="simulateShortage()">Simular faltante</button><button class="ghost" onclick="simulateDelivery()" '+(!r.risk?'disabled':'')+'>Simular recepción</button></div></section>';
}
function restrictionPage(){
 let list=relevant(),active=list.filter(t=>t.state!=='closed'),shown=restrictionFilter==='all'?list:restrictionFilter==='active'?active:list.filter(t=>t.state===restrictionFilter);
 return profileHeading('Gestión de restricciones','Seguimiento de acciones para mantener la continuidad de la obra','')+'<div class="cards">'+makeKpi('Restricciones abiertas',active.length,'Pendientes de liberación','warn')+makeKpi('Prioridad alta',active.filter(t=>t.priority==='Alta').length,'Requieren atención','danger')+makeKpi('Por verificar',active.filter(t=>t.state==='verify').length,'Evidencia pendiente de aprobación')+makeKpi('Liberadas',list.filter(t=>t.state==='closed').length,'Con confirmación humana','accent')+'</div>'+(mode==='admin'||mode==='cost'?stockPanel():'')+'<section class="panel"><div class="sectionhead"><h2>Acciones asignadas</h2><span class="muted">Motor de reglas · demostración</span></div>'+tabs([['all','Todas'],['active','Abiertas'],['working','En gestión'],['verify','Por verificar'],['closed','Liberadas']],restrictionFilter,'filterRestriction')+(shown.length?shown.slice().reverse().map(restrictionCard).join(''):'<div class="empty">No hay restricciones que coincidan con este filtro.</div>')+'</section><section class="panel"><h2>Historial verificable</h2><div class="r-history">'+flow.events.filter(e=>mode==='admin'||mode==='plan'||list.some(t=>t.key===e.key)).slice(0,12).map(e=>'<div><time>'+fmtDate(e.date)+'</time><span>'+esc(e.text)+'</span></div>').join('')+'</div></section><details class="panel"><summary>Alcance técnico y validación del agente</summary><p><b>Dueño:</b> administrador de obra; responsable por restricción: jefatura asignada.</p><p><b>Activación:</b> nuevo reporte o actualización de stock; se reevalúa al abrir las vistas.</p><p><b>Autonomía:</b> detecta condiciones, crea acciones sin duplicarlas, asigna responsables y deja trazabilidad. No compra materiales ni cambia la programación automáticamente.</p><p><b>Corrección:</b> la jefatura puede actualizar datos, aportar evidencia, devolver una acción o confirmar su liberación.</p><p><b>Datos:</b> stock, consumo, plazo de entrega, reporte, actividad y responsable. Se almacenan en el navegador.</p><p>Motor determinista de reglas. El módulo Agente IA permite enviar una revisión de datos operacionales al backend de referencia y solicitar recomendaciones de OpenAI si está configurado. Requiere autenticación, integración con el backend del equipo y validación en terreno.</p></details>';
}
function ganttRisk(s){
 const count=openRestrictions().filter(t=>t.stage===s.id).length;
 const prev=s.dep&&openRestrictions().some(t=>t.stage===s.dep);
 return count?'<div class="gantt-risk">'+count+' restricción'+(count!==1?'es':'')+' activa'+(count!==1?'s':'')+'</div>':prev?'<div class="gantt-risk muted-risk">Predecesora con restricciones</div>':'';
}
const previousDetail=stageDetail;
stageDetail=function(s){
 let content=previousDetail(s),tasks=openRestrictions().filter(t=>t.stage===s.id);
 return content.replace(/<\/div>$/,'<div class="restriction-link"><b>'+tasks.length+' restricción(es) activa(s)</b>'+(tasks.length?' · '+Array.from(new Set(tasks.map(t=>esc(t.title)))).join(' · '):'')+(mode!=='worker'?'<button class="secondary smallbutton" onclick="go(\'restrictions\')">Gestionar restricciones</button>':'')+'</div></div>');
};
const previousGeneric=generic;
generic=function(){
 if(page==='restrictions'&&mode!=='worker')return restrictionPage();
 let html=previousGeneric();
 if(page==='home'&&mode==='admin'){
  const active=openRestrictions(),risk=NexoRules.stockRisk(flow.stock);
  let panel='<section class="restriction-overview panel"><div class="row"><div><h2>Continuidad operacional</h2><p>'+active.length+' restricciones activas · '+active.filter(t=>t.priority==='Alta').length+' de prioridad alta'+(risk?.risk?' · Riesgo de faltante de cemento':'')+'</p></div><button onclick="go(\'restrictions\')">Gestionar restricciones</button></div></section>';
  let i=html.indexOf('<section class="panel">');if(i>=0)html=html.slice(0,i)+panel+html.slice(i);else html+=panel;
 }
 return html;
};
navIcons.restrictions='◎';
for(const r of ['admin','plan','cost','prev'])navs[r].splice(2,0,['restrictions','Restricciones']);
const previousRender=render;
render=function(){
 scanRestrictions();
 previousRender();
 if($('#stockForm'))$('#stockForm').onsubmit=updateStock;let navButton=Array.from($('#nav').querySelectorAll('button')).find(b=>b.textContent.includes('Restricciones'));if(navButton){let n=relevant().filter(t=>t.state!=='closed').length;if(n){let badgeEl=document.createElement('span');badgeEl.className='navcount';badgeEl.textContent=n;navButton.append(badgeEl)}}
};
render();
