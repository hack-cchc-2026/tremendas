// Structured demo data for the other frequent constraints: workforce and supply.
if(!flow.crew)flow.crew={required:12,present:12,qualifiedAvailable:3,stage:'I'};
if(!flow.order)flow.order={supplier:'Proveedor eléctrico (ficticio)',material:'Canalizaciones eléctricas',daysToNeed:2,daysToDelivery:2,received:false,stage:'I'};
const signature=(x)=>JSON.stringify(x);
function syncResourceTask(kind,condition,specification,evidence){
  let t=flow.tasks.find(t=>t.kind===kind&&t.state!=='closed'),sig=signature(kind==='crew'?flow.crew:flow.order);
  if(condition&&!t){
    createTask({...specification,key:kind+'-'+Date.now(),kind,evidence,lastSignature:sig});
    t=flow.tasks.find(x=>x.kind===kind&&x.state!=='closed');
  }
  if(t&&condition){
    t.evidence=evidence;t.priority=specification.priority;
    t.lastSignature=sig;t.manualVerification=false;
    if(t.state==='verify'){t.state='working';journal('Restricción reaparece. Se devuelve a gestión: '+t.title,t.key);}
  }
  if(t&&!condition&&t.state!=='verify'&&!t.manualVerification){
    t.state='verify';t.note=kind==='crew'?'Dotación registrada suficiente. Falta confirmar en terreno.':'Entrega o fecha registrada compatible con la necesidad. Confirmar recepción/compromiso.';
    journal('La condición fue corregida según los datos registrados: '+t.title,t.key);
  }
}
const priorScan=scanRestrictions;
scanRestrictions=function(){
  priorScan();
  const c=NexoRules.crewRisk(flow.crew),o=NexoRules.supplierRisk(flow.order);
  if(c)syncResourceTask('crew',c.risk,{stage:flow.crew.stage,title:'Dotación insuficiente · Instalaciones',source:'Control de cuadrillas',owner:'plan',priority:c.unfilled>0?'Alta':'Media',rule:'Revisar disponibilidad y competencias de los candidatos. Proponer reasignación o reprogramación al supervisor, sin asignarla automáticamente.'},'Dotación requerida: '+flow.crew.required+'; presentes: '+flow.crew.present+'; faltan '+c.missing+'; candidatos calificados declarados: '+c.candidates+'; puestos sin cobertura estimada: '+c.unfilled+'.');
  if(o)syncResourceTask('supplier',o.risk,{stage:flow.order.stage,title:'Entrega en riesgo · '+flow.order.material,source:'Orden de compra simulada',owner:'cost',priority:'Alta',rule:'Confirmar la fecha de entrega con el proveedor y comunicar el riesgo a planificación. Evaluar una alternativa autorizada.'},'Necesidad en '+flow.order.daysToNeed+' días; entrega estimada en '+flow.order.daysToDelivery+' días. Diferencia: '+o.delay+' días.');
  persistFlow();
};
const priorChange=changeRestriction;
changeRestriction=function(key,action){
 let t=flow.tasks.find(x=>x.key===key);
 if(t&&['crew','supplier'].includes(t.kind)&&['verify','close'].includes(action)){
   let r=t.kind==='crew'?NexoRules.crewRisk(flow.crew):NexoRules.supplierRisk(flow.order);
   if(!r||r.risk){notify('Todavía existe la condición detectada. Actualiza los datos antes de liberar.');return}
 }
 priorChange(key,action);
};
function resourceEdit(kind,e){
 e.preventDefault();
 if(kind==='crew'){
  if(!['admin','plan'].includes(mode))return;
  let c={required:+$('#creq').value,present:+$('#cpres').value,qualifiedAvailable:+$('#cqual').value,stage:'I'};
  if(!NexoRules.crewRisk(c)){notify('Revisa las cantidades de personal.');return}flow.crew=c;
  journal('Dotación actualizada: '+c.present+' de '+c.required+' trabajadores presentes.','crew');
 }else{
  if(!['admin','cost'].includes(mode))return;
  let o={...flow.order,daysToNeed:+$('#oneed').value,daysToDelivery:+$('#odelivery').value,received:$('#oreceived').checked};
  if(!NexoRules.supplierRisk(o)){notify('Revisa las fechas relativas.');return}flow.order=o;
  journal('Orden actualizada: entrega en '+o.daysToDelivery+' días; necesidad en '+o.daysToNeed+' días.','supplier');
 }
 scanRestrictions();render();notify('Datos actualizados y restricciones reevaluadas.');
}
function scenarioResource(name,resolve=false){
 if(name==='crew'&&['admin','plan'].includes(mode)){
  flow.crew=resolve?{required:12,present:12,qualifiedAvailable:0,stage:'I'}:{required:12,present:8,qualifiedAvailable:3,stage:'I'};
  journal(resolve?'Simulación: supervisor confirma dotación completa.':'Simulación: cuatro ausencias en Instalaciones.','crew');
 }else if(name==='supplier'&&['admin','cost'].includes(mode)){
  flow.order={...flow.order,daysToNeed:2,daysToDelivery:resolve?2:5,received:false};
  journal(resolve?'Simulación: proveedor confirma entrega compatible.':'Simulación: proveedor informa retraso de tres días.','supplier');
 }else return;
 scanRestrictions();render();notify('Escenario ficticio actualizado.');
}
function personnelPanel(){
 let c=flow.crew,r=NexoRules.crewRisk(c),can=['admin','plan'].includes(mode);
 return '<section class="panel"><div class="sectionhead"><h2>Personal · cuadrilla de Instalaciones</h2>'+badge(r.risk?'Dotación insuficiente':'Dotación suficiente',r.risk?'warn':'success')+'</div><div class="stock-grid"><div class="stock-metric"><small>Requeridos</small><b>'+c.required+'</b></div><div class="stock-metric"><small>Presentes</small><b>'+c.present+'</b></div><div class="stock-metric"><small>Candidatos disponibles</small><b>'+r.candidates+'</b></div><div class="stock-metric"><small>Brecha sin cobertura</small><b>'+r.unfilled+'</b></div></div><div class="callout '+(r.risk?'warning':'')+'">'+(r.risk?'Faltan '+r.missing+' personas. Existen '+r.candidates+' candidatos declarados con competencias; verificar su disponibilidad, acreditación y compatibilidad con otras tareas antes de reasignar.':'La dotación registrada cubre la necesidad. Confirma la disponibilidad real en terreno.')+' No se utilizan diagnósticos ni datos médicos para recomendar asignaciones.</div>'+(can?'<details class="stock-details"><summary>Actualizar dotación</summary><form class="formgrid" id="crewForm"><label class="field">Requeridos<input type="number" id="creq" min="1" step="1" required value="'+c.required+'"></label><label class="field">Presentes<input id="cpres" type="number" min="0" step="1" required value="'+c.present+'"></label><label class="field">Candidatos calificados disponibles<input id="cqual" type="number" min="0" step="1" required value="'+c.qualifiedAvailable+'"></label><button type="submit">Actualizar dotación</button></form></details><div class="r-actions"><button class="secondary" onclick="scenarioResource(\'crew\')">Simular ausencias</button><button class="ghost" onclick="scenarioResource(\'crew\',true)">Simular cobertura confirmada</button></div>':'')+'</section>';
}
function suppliersPanel(){
 let o=flow.order,r=NexoRules.supplierRisk(o),can=['admin','cost'].includes(mode);
 return '<section class="panel"><div class="sectionhead"><h2>Proveedores · abastecimiento eléctrico</h2>'+badge(r.risk?'Entrega en riesgo':o.received?'Recibida':'En plazo',r.risk?'warn':'success')+'</div><div class="stock-grid"><div class="stock-metric"><small>Proveedor</small><b class="resource-small">'+esc(o.supplier)+'</b></div><div class="stock-metric"><small>Material</small><b class="resource-small">'+esc(o.material)+'</b></div><div class="stock-metric"><small>Necesario en</small><b>'+o.daysToNeed+' días</b></div><div class="stock-metric"><small>Entrega estimada</small><b>'+o.daysToDelivery+' días</b></div></div><div class="callout '+(r.risk?'warning':'')+'">'+(r.risk?'La entrega se estima '+r.delay+' días después de la necesidad. Planificación debe confirmar una alternativa antes de comprometer el inicio.':'No se detecta atraso con las fechas relativas registradas. No implica una entrega garantizada.')+'</div>'+(can?'<details class="stock-details"><summary>Actualizar orden</summary><form id="orderForm" class="formgrid"><label class="field">Días hasta necesidad<input id="oneed" type="number" min="0" step="1" required value="'+o.daysToNeed+'"></label><label class="field">Días hasta entrega<input id="odelivery" type="number" min="0" step="1" required value="'+o.daysToDelivery+'"></label><label class="check"><input type="checkbox" id="oreceived" '+(o.received?'checked':'')+'> Recepción informada</label><button type="submit">Actualizar orden</button></form></details><div class="r-actions"><button class="secondary" onclick="scenarioResource(\'supplier\')">Simular atraso de proveedor</button><button class="ghost" onclick="scenarioResource(\'supplier\',true)">Simular nueva fecha</button></div>':'')+'</section>';
}
function resourcesPage(){
 return profileHeading('Recursos y abastecimiento','Gestión de restricciones antes de que afecten la programación','')+personnelPanel()+suppliersPanel()+'<section class="panel"><div class="sectionhead"><h2>Seguimiento generado por el sistema</h2><button class="secondary" onclick="go(\'restrictions\')">Ver restricciones</button></div>'+flow.tasks.filter(t=>['crew','supplier'].includes(t.kind)).slice().reverse().map(restrictionCard).join('')+'</section>';
}
function downloadEvidence(){
 let evidence={project:'NexoObra',generatedAt:stamp(),scenario:'Datos simulados, motor determinista, no resultados de una obra real.',rules:{stock:'Cobertura = stock / consumo diario; objetivo = consumo × (plazo + reserva)',crew:'Brecha = requeridos − presentes, candidatos sujetos a confirmación',supplier:'Atraso = fecha estimada de entrega − fecha de necesidad'},metrics:{created:flow.tasks.length,closed:flow.tasks.filter(t=>t.state==='closed').length,open:openRestrictions().length},events:flow.events.filter(e=>!e.text.includes('Evidencia registrada'))};
 let blob=new Blob([JSON.stringify(evidence,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='NexoObra_evidencia_demo.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
const priorGenericResources=generic;
generic=function(){if(page==='resources'&&['admin','plan','cost'].includes(mode))return resourcesPage();let v=priorGenericResources();if(page==='restrictions'&&mode==='admin')v=v.replace('<h2>Historial verificable</h2>','<div class="sectionhead"><h2>Historial verificable</h2><button class="secondary smallbutton" onclick="downloadEvidence()">Descargar evidencia JSON</button></div>');return v;}
const priorRenderResources=render;
render=function(){priorRenderResources();if($('#crewForm'))$('#crewForm').onsubmit=e=>resourceEdit('crew',e);if($('#orderForm'))$('#orderForm').onsubmit=e=>resourceEdit('supplier',e)};
navIcons.resources='▧';for(const p of ['admin','plan','cost'])navs[p].splice(3,0,['resources','Recursos y proveedores']);
render();
