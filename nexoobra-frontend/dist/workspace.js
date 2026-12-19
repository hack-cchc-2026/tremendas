/* Role-specific frontend. Local demo data; server authorization is not implemented. */
let planFilter='all', costFilter='all', prevFilter='all', workerFilter='all', costScope='all', activityForReport=null;
const navIcons={home:'▦',gantt:'▤',costs:'▥',safety:'◇',inbox:'☷',report:'＋'};
const categoryIcons={advance:'▤',medical:'✚',accident:'!',material:'□',equipment:'⚒',quality:'✓'};
const reportCopy={advance:'Informa lo ejecutado, el avance y los impedimentos.',medical:'Adjunta un justificativo ficticio para seguimiento.',accident:'Registra un accidente de persona para evaluación.',material:'Informa pérdidas, derrames o daños de insumos.',equipment:'Reporta una avería o daño de maquinaria.',quality:'Registra un error, retrabajo o no conformidad.'};
const stateColor=s=>s==='Pendiente'||s==='Requiere antecedentes'?'warn':s==='Derivado'?'info':['Validado','Recibido','Cerrado','Evaluación registrada'].includes(s)?'success':'neutral';
const ownReports=()=>reports.filter(r=>['Trabajador / capataz','Trabajador','Capataz'].includes(r.owner));
const countOpen=list=>list.filter(unresolved).length;
const plannedRows=()=>reports.filter(r=>r.type==='advance');
function moneyCompact(n){return '$'+(n/1000000).toLocaleString('es-CL',{maximumFractionDigits:1})+' M'}
function profileHeading(t,s,action='Nuevo reporte'){
  return '<div class="profile-heading"><div><h1>'+esc(t)+'</h1><div class="muted">'+esc(s)+'</div></div>'+(action?'<button class="primary-action" onclick="go(\'report\')">'+esc(action)+'</button>':'')+'</div>';
}
function makeKpi(name,value,sub,accent=''){
  return '<div class="card '+(accent?'kpi-'+accent:'')+'"><small>'+esc(name)+'</small><b>'+esc(value)+'</b><small class="kpi-sub">'+esc(sub)+'</small></div>';
}
function tabs(options,active,handler){return '<div class="tabs" role="group" aria-label="Filtrar">'+options.map(([v,n])=>'<button class="'+(v===active?'active':'')+'" aria-pressed="'+(v===active)+'" onclick="'+handler+'(\''+v+'\')">'+n+'</button>').join('')+'</div>'}
function setPlanFilter(v){planFilter=v;render()}function setCostFilter(v){costFilter=v;render()}function setPrevFilter(v){prevFilter=v;render()}function setWorkerFilter(v){workerFilter=v;render()}
function filtered(list,f){return f==='all'?list:f==='pending'?list.filter(unresolved):list.filter(r=>r.type===f)}
function statusLegend(list){
 let groups=[['Pendientes',list.filter(r=>r.status==='Pendiente'||r.status==='Requiere antecedentes').length,'#d4913d'],['En revisión',list.filter(r=>r.status==='Derivado').length,'#477bb0'],['Procesados',list.filter(r=>!['Pendiente','Requiere antecedentes','Derivado'].includes(r.status)).length,'#087e79']];
 let total=list.length,start=0,stops=groups.map(g=>{let end=start+(total?g[1]*100/total:0),str=g[2]+' '+start+'% '+end+'%';start=end;return str});
 return '<div class="donut-layout"><div class="donut" style="background:'+(total?'conic-gradient('+stops.join(',')+')':'#e9eff1')+'"><div class="donut-value">'+total+'<small>reportes</small></div></div><div class="donut-list">'+groups.map(g=>'<div><i style="background:'+g[2]+'"></i><span>'+g[0]+'</span><b>'+g[1]+'</b></div>').join('')+'</div></div>'
}
function chartCompare(items,isCost=false){
 let max=isCost?Math.max(1,...items.flatMap(i=>[i.plan,i.real])):100;
 return '<div class="chartlegend"><span><i style="background:#a7b7c5"></i>'+ (isCost?'Presupuesto':'Planificado')+'</span><span><i style="background:#087e79"></i>'+ (isCost?'Costo real':'Avance real')+'</span></div>'+items.map(i=>'<div class="chartrow"><span>'+esc(i.name)+'</span><div class="bars" aria-label="'+esc(i.name)+'"><div class="barline plan" title="'+(isCost?money(i.plan):i.plan+'%')+'"><span style="width:'+Math.min(100,i.plan/max*100)+'%"></span></div><div class="barline real '+(isCost&&i.real>i.plan?'over':'')+'" title="'+(isCost?money(i.real):i.real+'%')+'"><span style="width:'+Math.min(100,i.real/max*100)+'%"></span></div></div><strong>'+(isCost?moneyCompact(i.real):i.real+'% / '+i.plan+'%')+'</strong></div>').join('');
}
function startReport(type,stageId=null){currentType=type;activityForReport=stageId;go('report')}
function reportCard(r,canReview=false){
 let personal=['medical','accident'].includes(r.type),costVisible=['admin','cost'].includes(mode)||(mode==='worker'&&ownReports().some(x=>x.id===r.id));
 let controls=canReview&&['Pendiente','Requiere antecedentes'].includes(r.status);
 return '<article class="report"><div class="row"><strong class="itemtitle">'+esc(labels[r.type])+' · '+esc(stage(r.stage).name)+'</strong>'+badge(r.status,stateColor(r.status))+'</div><div class="report-meta"><small>Reporte '+esc(r.id)+' · '+esc(r.date)+' · '+esc(r.owner)+'</small></div><p>'+esc(r.desc)+'</p>'+(r.type==='advance'?'<p><b>Avance informado:</b> '+esc(r.progress)+'%</p>':'')+(costVisible&&r.amount?'<p><b>Impacto económico estimado:</b> '+money(r.amount)+'</p>':'')+(r.file?'<small>Archivo de prueba: '+esc(r.file)+'</small>':'')+(r.response?'<div class="response"><b>Respuesta del responsable</b><p>'+esc(r.response)+'</p></div>':'')+(r.safetyNote&&mode==='prev'?'<div class="response">Revisión preventiva: '+esc(r.safetyNote)+'</div>':'')+(controls?'<div class="report-actions"><button class="smallbutton" onclick="review('+Number(r.id)+')">'+(r.type==='accident'?'Derivar para evaluación':r.type==='medical'?'Acusar recepción':r.type==='advance'?'Validar avance':'Validar costo')+'</button><button class="ghost smallbutton" onclick="requestInfo('+Number(r.id)+')">Solicitar antecedentes</button></div>':'')+(mode==='prev'&&!personal&&r.type!=='advance'&&!r.safetyNote?'<div class="report-actions"><button class="secondary smallbutton" onclick="markSafety('+Number(r.id)+')">Registrar revisión preventiva</button></div>':'')+'</article>';
}
function markSafety(id){let r=reports.find(r=>r.id===id);if(mode!=='prev'||!r)return;r.safetyNote='Revisado por prevención. Coordinar el cierre operacional con el área responsable.';save();render();notify('Revisión preventiva registrada.')}
function reportList(list,can=false){return list.length?list.slice().reverse().map(r=>reportCard(r,can)).join(''):'<div class="empty">No hay reportes que coincidan con este filtro.</div>'}
function plannerHome(){
 const s=stage(own),p=s.dep?stage(s.dep):null,after=stages.filter(x=>x.dep===s.id);
 let available=p?progress(p)>=100:true;
 return profileHeading('Mi planificación','Control de avance · coordinación entre especialidades')+
 '<div class="cards">'+makeKpi('Mi etapa',s.name,'Especialidad seleccionada','accent')+makeKpi('Avance real',progress(s)+'%','Plan: '+s.plan+'%',delta(s)<0?'warn':'accent')+makeKpi('Desviación',(delta(s)>0?'+':'')+delta(s)+' p.p.','Respecto al plan',delta(s)<0?'warn':'accent')+makeKpi('Reportes por validar',countOpen(plannedRows().filter(r=>r.stage===own)),'De mi especialidad')+'</div>'+
 '<section class="panel"><div class="sectionhead"><h2>Dependencias y liberación de frentes</h2>'+badge(available?'Predecesora completada':'Coordinación pendiente',available?'success':'warn')+'</div><div class="dep-flow">'+(p?'<div class="depbox"><small>Etapa anterior</small><strong>'+p.name+'</strong><b>'+progress(p)+'%</b></div><div class="depsep">›</div>':'')+'<div class="depbox self"><small>Mi etapa</small><strong>'+s.name+'</strong><b>'+progress(s)+'%</b></div>'+(after.length?'<div class="depsep">›</div><div class="depbox"><small>Etapa siguiente</small><strong>'+after.map(x=>x.name).join(', ')+'</strong><b>'+progress(after[0])+'%</b></div>':'')+'</div><div class="callout '+(available?'':'warning')+'"><b>Inicio base: semana '+(s.from+1)+'.</b> '+(available?'La predecesora no presenta avance pendiente registrado. Confirma la liberación del frente.':'La actividad anterior todavía no está completada. La fecha real de liberación debe confirmarse con el responsable; el plan base no constituye una fecha confirmada.')+'</div></section>'+gantt(true)+
 '<div class="split"><section class="panel"><h2>Real frente a planificado</h2>'+chartCompare(stages.filter(x=>x.id===own||compare.includes(x.id)||x.id===s.dep).map(x=>({name:x.name,plan:x.plan,real:progress(x)})))+'</section><section class="panel"><div class="sectionhead"><h2>Reportes de mi etapa</h2><button class="secondary smallbutton" onclick="startReport(\'advance\',\''+own+'\')">Registrar avance</button></div>'+reportList(plannedRows().filter(r=>r.stage===own),true)+'</section></div>';
}
function plannerInbox(){
 let list=plannedRows().filter(r=>r.stage===own);
 return profileHeading('Reportes de avance','Revisa y valida los reportes de la especialidad seleccionada')+
 '<section class="panel"><div class="toolbar"><label>Mi especialidad <select id="own">'+stages.map(s=>'<option value="'+s.id+'" '+(s.id===own?'selected':'')+'>'+s.name+'</option>').join('')+'</select></label></div>'+tabs([['all','Todos'],['pending','Por revisar']],planFilter,'setPlanFilter')+reportList(filtered(list,planFilter),true)+'</section><section class="panel"><h2>Restricciones de recursos</h2>'+reportList(costReports().filter(r=>r.stage===own))+'</section>';
}
function pickCostScope(v){costScope=v;render()}
function costHome(){
 let ss=stages.filter(s=>costScope==='all'||s.id===costScope),cs=costReports().filter(r=>costScope==='all'||r.stage===costScope),b=ss.reduce((a,s)=>a+costRows.find(c=>c.name===s.name).budget,0),c=ss.reduce((a,s)=>a+stageCosts(s),0),pending=cs.filter(unresolved).reduce((a,r)=>a+(+r.amount||0),0);
 let over=ss.filter(s=>stageCosts(s)>costRows.find(x=>x.name===s.name).budget).length;
 return profileHeading('Control de costos','Presupuestos, gastos y justificación de desviaciones')+
 '<div class="toolbar"><label>Partidas <select id="costScope"><option value="all">Proyecto completo</option>'+stages.map(s=>'<option value="'+s.id+'" '+(costScope===s.id?'selected':'')+'>'+s.name+'</option>').join('')+'</select></label></div><div class="cards">'+makeKpi('Presupuesto',money(b),'Base aprobada de demostración','accent')+makeKpi('Costo acumulado',money(c),Math.round(c/b*100)+'% del presupuesto')+makeKpi('Monto por justificar',money(pending),'Impacto informado, no contabilizado','warn')+makeKpi('Partidas sobre presupuesto',over+' de '+ss.length,'Costo acumulado vs. presupuesto',over?'danger':'accent')+'</div>'+
 '<div class="split"><section class="panel"><h2>Presupuesto vs. costo real</h2>'+chartCompare(ss.map(s=>({name:s.name,plan:costRows.find(c=>c.name===s.name).budget,real:stageCosts(s)})),true)+'</section><section class="panel"><h2>Estado de justificaciones</h2>'+statusLegend(cs)+'<p class="muted">Los costos estimados de incidentes solo se suman al acumulado al ser validados.</p><button class="secondary" onclick="go(\'inbox\')">Revisar justificaciones</button></section></div>'+
 '<section class="panel"><h2>Detalle por partida</h2><div class="scroll"><table class="table"><thead><tr><th>Partida</th><th>Presupuesto</th><th>Real acumulado</th><th>Diferencia</th><th>Estado</th></tr></thead><tbody>'+ss.map(s=>{let b=costRows.find(c=>c.name===s.name).budget,r=stageCosts(s),d=r-b;return '<tr><td><button class="rowlink" onclick="pickCostScope(\''+s.id+'\')">'+s.name+'</button></td><td class="num">'+money(b)+'</td><td class="num">'+money(r)+'</td><td class="num">'+money(d)+'</td><td>'+badge(d>0?'Sobre presupuesto':'Dentro del presupuesto',d>0?'danger':'success')+'</td></tr>'}).join('')+'</tbody></table></div><p class="muted">Diferencia acumulada respecto al presupuesto total; no es una proyección del costo final.</p></section>';
}
function costInbox(){
 let cs=costReports().filter(r=>costScope==='all'||r.stage===costScope);
 return profileHeading('Justificación de costos','Origen del costo, partida afectada y estado de validación')+'<section class="panel"><div class="toolbar"><label>Partida <select id="costScope"><option value="all">Todas las partidas</option>'+stages.map(s=>'<option value="'+s.id+'" '+(costScope===s.id?'selected':'')+'>'+s.name+'</option>').join('')+'</select></label></div>'+tabs([['all','Todos'],['pending','Por revisar'],['material','Materiales'],['equipment','Equipos'],['quality','Calidad']],costFilter,'setCostFilter')+reportList(filtered(cs,costFilter),true)+'</section>';
}
function incidentChart(list){
 let entries=stages.map(s=>({name:s.name,total:list.filter(r=>r.stage===s.id).length,open:list.filter(r=>r.stage===s.id&&unresolved(r)).length})),max=Math.max(1,...entries.map(e=>e.total));
 return '<div class="chartlegend"><span><i style="background:#a7b7c5"></i>Total</span><span><i style="background:#d4913d"></i>Abiertos</span></div>'+entries.map(e=>'<div class="chartrow"><span>'+e.name+'</span><div class="bars"><div class="barline plan"><span style="width:'+e.total/max*100+'%"></span></div><div class="barline"><span style="width:'+e.open/max*100+'%;background:#d4913d"></span></div></div><strong>'+e.open+' / '+e.total+'</strong></div>').join('');
}
function prevHome(){
 let list=[...safetyReports(),...costReports()],person=safetyReports().filter(r=>r.type==='accident'),medical=safetyReports().filter(r=>r.type==='medical');
 return profileHeading('Seguridad y prevención','Incidentes de personas, materiales, equipos y calidad')+
 '<div class="cards">'+makeKpi('Accidentes informados',person.length,'Pendientes: '+countOpen(person),'danger')+makeKpi('Justificativos médicos',medical.length,'Pendientes: '+countOpen(medical)) +makeKpi('Daños y fallas',costReports().length,'Revisión preventiva: '+costReports().filter(r=>r.safetyNote).length,'warn')+makeKpi('Casos personales abiertos',countOpen(safetyReports()),'Recepción y evaluación','warn')+'</div>'+
 '<div class="split"><section class="panel"><h2>Distribución de reportes</h2>'+statusLegend(list)+'</section><section class="panel"><h2>Incidentes por actividad</h2>'+incidentChart(list)+'<p class="muted">Reportes abiertos respecto al total registrado por actividad.</p></section></div>'+
 '<section class="panel"><div class="sectionhead"><h2>Casos por revisar</h2><button class="secondary smallbutton" onclick="go(\'inbox\')">Abrir bandeja</button></div><div class="callout warning">El reporte de un accidente no equivale a una calificación laboral. La respuesta definitiva debe provenir de la evaluación correspondiente.</div>'+reportList(safetyReports().filter(unresolved),true)+'</section>';
}
function prevInbox(){
 let list=[...safetyReports(),...costReports()];
 return profileHeading('Bandeja de prevención','Seguimiento de casos y revisión preventiva')+
 '<section class="panel">'+tabs([['all','Todos'],['pending','Abiertos'],['accident','Accidentes'],['medical','Justificativos'],['material','Materiales'],['equipment','Equipos'],['quality','Calidad']],prevFilter,'setPrevFilter')+
 (filtered(list,prevFilter).length?filtered(list,prevFilter).slice().reverse().map(r=>reportCard(r,['medical','accident'].includes(r.type))).join(''):'<div class="empty">No hay reportes en esta categoría.</div>')+'</section>';
}
function workerHome(){
 let list=ownReports();
 return profileHeading('Mi jornada','Consulta la programación y comunica situaciones de terreno','')+
 '<div class="worker-hero"><div><h2>Reporta desde terreno</h2><p>Elige qué necesitas informar. Tu reporte se dirige al área responsable.</p></div><button onclick="go(\'inbox\')">Ver mis reportes</button></div><section class="panel"><h2>¿Qué quieres informar?</h2><div class="quick-grid">'+['advance','accident','medical','material','equipment','quality'].map(t=>'<button class="quickcard '+(t==='accident'?'urgent':'')+'" onclick="startReport(\''+t+'\')"><span class="quick-icon" aria-hidden="true">'+categoryIcons[t]+'</span><strong>'+labels[t]+'</strong><small>'+reportCopy[t]+'</small></button>').join('')+'</div><p class="muted">El registro de avance es voluntario en este prototipo. Los responsables de obra también pueden reportar.</p></section><div class="cards">'+makeKpi('Mis reportes',list.length,'Historial local')+makeKpi('Abiertos',countOpen(list),'En seguimiento','warn')+makeKpi('Procesados',list.length-countOpen(list),'Con respuesta','accent')+makeKpi('Planificación','6 semanas','Consulta Gantt')+'</div><section class="panel"><div class="sectionhead"><h2>Últimos reportes</h2><button class="secondary smallbutton" onclick="go(\'inbox\')">Ver todos</button></div>'+reportList(list.slice(-3))+'</section>';
}
function workerInbox(){
 return profileHeading('Mis reportes','Consulta estados y respuestas de los responsables')+
 '<section class="panel">'+tabs([['all','Todos'],['pending','Abiertos'],['advance','Avances'],['medical','Justificativos'],['accident','Accidentes'],['material','Materiales'],['equipment','Equipos']],workerFilter,'setWorkerFilter')+reportList(filtered(ownReports(),workerFilter))+'</section>';
}
function improvedReportForm(){
 let defaultStage=activityForReport||(mode==='plan'?own:'I');
 return profileHeading('Nuevo reporte','Registro voluntario de información de terreno','')+
 '<section class="panel report-form"><form id="reportForm" class="formgrid form-grid-large"><label class="field span">¿Qué ocurrió?<select id="rtype">'+Object.entries(labels).map(([k,v])=>'<option value="'+k+'" '+(k===currentType?'selected':'')+'>'+v+'</option>').join('')+'</select></label><div class="callout span" id="helper"></div><label class="field">Actividad o especialidad<select id="rstage">'+stages.map(s=>'<option value="'+s.id+'" '+(s.id===defaultStage?'selected':'')+'>'+s.name+'</option>').join('')+'</select></label><label class="field">Fecha del reporte<input type="date" id="rdate" value="2026-12-18" required></label><label class="field span">Descripción del hecho<textarea required id="desc" placeholder="¿Qué ocurrió? Describe las circunstancias y el impacto observado. Usa datos ficticios."></textarea></label><label class="field" id="extra"></label><label class="field span filebox">Evidencia o justificativo (opcional)<input id="attach" type="file" accept=".pdf,.png,.jpg,.jpeg"><small>Este prototipo solo conserva el nombre del archivo; no sube el documento. No uses información médica real.</small></label><div class="callout span routebox" id="route"></div><div class="row span"><button class="ghost" type="button" onclick="go(\'home\')">Cancelar</button><button type="submit">Enviar reporte</button></div></form></section>';
}
const baseExtra=extra;
extra=function(){baseExtra();let t=$('#rtype').value;$('#helper').textContent=reportCopy[t];if(t==='advance')$('#value').value=progress(stage($('#rstage').value));};
const baseGeneric=generic;
generic=function(){
 if(page==='report')return improvedReportForm();
 if(page==='gantt')return profileHeading('Planificación compartida','Carta Gantt · avance físico y dependencias','')+gantt(mode==='plan');
 if(mode==='admin')return baseGeneric();
 if(mode==='plan')return page==='inbox'?plannerInbox():plannerHome();
 if(mode==='cost')return page==='inbox'?costInbox():costHome();
 if(mode==='prev')return page==='inbox'?prevInbox():prevHome();
 return page==='inbox'?workerInbox():workerHome();
};
let originalRender=render;
render=function(){
 originalRender();
 let nav=$('#nav'),count=mode==='plan'?countOpen(plannedRows().filter(r=>r.stage===own)):mode==='cost'?countOpen(costReports()):mode==='prev'?countOpen(safetyReports()):mode==='worker'?countOpen(ownReports()):0;
 nav.innerHTML='<div class="navlabel">Espacio de trabajo</div>'+navs[mode].map(([v,n])=>'<button class="'+(page===v?'active':'')+'" aria-current="'+(page===v?'page':'false')+'" onclick="go(\''+v+'\')"><span class="navicon" aria-hidden="true">'+navIcons[v]+'</span><span class="navtext">'+n+'</span>'+(v==='inbox'&&count?'<span class="navcount">'+count+'</span>':'')+'</button>').join('')+'<div class="navproject"><span class="dot"></span><small>Proyecto activo</small><strong>Edificio Alameda</strong><small>Santiago, Chile</small></div>';
 if($('#costScope'))$('#costScope').onchange=e=>pickCostScope(e.target.value);
 if($('#own'))$('#own').onchange=e=>{own=e.target.value;selectedStage=own;render();};
 if($('#rstage'))$('#rstage').onchange=()=>{if($('#rtype').value==='advance')$('#value').value=progress(stage($('#rstage').value))};
};
const originalGo=go;
go=function(p){if(p!=='report')activityForReport=null;originalGo(p);window.scrollTo({top:0,behavior:'instant'})};
let roleSelect=$('#role');
let roleWrap=document.createElement('div');roleWrap.className='role-selector';let roleLabel=document.createElement('label');roleLabel.htmlFor='role';roleLabel.textContent='Perfil de demostración';roleSelect.parentNode.insertBefore(roleWrap,roleSelect);roleWrap.append(roleLabel,roleSelect);
roleSelect.onchange=e=>{mode=e.target.value;page='home';activityForReport=null;render();window.scrollTo(0,0)};
render();
