// Same-origin integration for the reference backend; no browser API credentials.
const agentState={health:null,record:null,facts:[],result:null,error:'',busy:false,checked:false,revision:null};
const agentOwners={cost:'Costos / bodega',plan:'Planificación',prev:'Prevención',admin:'Administrador'};
function snapshotForAgent(){
 return {
  stock:{quantity:flow.stock.quantity,daily:flow.stock.daily,lead:flow.stock.lead,reserve:flow.stock.reserve},
  crew:{required:flow.crew.required,present:flow.crew.present,qualifiedAvailable:flow.crew.qualifiedAvailable,stage:flow.crew.stage},
  order:{daysToNeed:flow.order.daysToNeed,daysToDelivery:flow.order.daysToDelivery,received:flow.order.received,stage:flow.order.stage},
  activities:stages.map(s=>({id:s.id,actual:progress(s),plan:s.plan})),
  incidents:reports.filter(r=>['material','equipment','quality'].includes(r.type)&&unresolved(r)).map(r=>({id:r.id,stage:r.stage,type:r.type})).slice(-100)
 };
}
async function agentRequest(path,options={}){
 const response=await fetch(path,{...options,headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(45000)});
 let data;try{data=await response.json()}catch{throw new Error('No se encontró la API de NexoObra. Inicia el servidor de referencia o configura el backend del equipo.')}
 if(!response.ok)throw new Error(data.error||'No fue posible comunicarse con el servidor.');
 return data;
}
function applyAgentRecord(data){agentState.record=data.record;agentState.facts=data.facts||[];agentState.revision=data.record?.revision||0;agentState.result=null}
async function agentAction(action){
 if(mode!=='admin'||agentState.busy)return;
 agentState.busy=true;agentState.error='';if(page==='agent')render();
 try{
  if(action==='connect'){
   agentState.health=await agentRequest('/api/health');
   if(agentState.health.contractVersion!==1)throw new Error('Versión de API incompatible.');
   applyAgentRecord(await agentRequest('/api/projects/demo/snapshot'));
  }else if(action==='publish'){
   if(agentState.revision===null)throw new Error('Conecta el servidor antes de publicar.');
   applyAgentRecord(await agentRequest('/api/projects/demo/snapshot',{method:'PUT',body:JSON.stringify({expectedRevision:agentState.revision,snapshot:snapshotForAgent()})}));
  }else if(action==='analyze'){
   if(!agentState.record)throw new Error('Publica una revisión antes de analizar.');
   agentState.result=null;
   const out=await agentRequest('/api/projects/demo/analyze',{method:'POST',body:JSON.stringify({revision:agentState.record.revision})});
   if(out.source!=='openai'||out.revision!==agentState.record.revision)throw new Error('El análisis no corresponde a la revisión activa.');
   agentState.result=out;
  }
 }catch(e){agentState.error=e.name==='TimeoutError'?'Se agotó el tiempo de conexión.':e.message;if(action==='connect'){agentState.health=null;agentState.revision=null}}
 finally{agentState.checked=true;agentState.busy=false;if(page==='agent'&&mode==='admin')render()}
}
function agentPanel(){
 const state=agentState,ready=state.health?.status==='ok',record=state.record,ai=ready&&state.health.aiConfigured,disabled=state.busy?' disabled':'';
 const status=ready?'API conectada':state.checked?'Sin conexión':'Conexión pendiente';
 const local=snapshotForAgent();
 const factText=f=>f.id==='STOCK'?'Cobertura: '+Number(f.evidence.coverage).toFixed(1)+' días · faltante para objetivo: '+f.evidence.shortfall+' sacos':f.id==='CREW'?'Brecha: '+f.evidence.missing+' personas · sin cobertura estimada: '+f.evidence.unfilled:f.id==='ORDER'?'Diferencia de entrega: '+f.evidence.delay+' días':f.id.startsWith('ADV-')?'Brecha: '+f.evidence.delta+' puntos porcentuales':'Tipo: '+f.evidence.type;
 return profileHeading('Agente de continuidad','Análisis de riesgos a partir de una revisión operacional del servidor','')+
 '<section class="panel agent-panel"><div class="sectionhead"><h2>Conexión y datos</h2>'+badge(status,ready?'success':'warn')+'</div><p class="muted">Entorno de demostración · solo datos estructurados ficticios. No se envían descripciones, nombres, documentos médicos ni costos personales.</p><div class="agent-metrics"><div><small>Servicio de IA</small><b>'+ (ai?'OpenAI configurado':ready?'Sin configuración':'No verificado')+'</b></div><div><small>Revisión del servidor</small><b>'+(record?'#'+record.revision:'Sin datos')+'</b></div><div><small>Stock de esta sesión</small><b>'+local.stock.quantity+' sacos</b></div></div><div class="r-actions"><button class="secondary" onclick="agentAction(\'connect\')"'+disabled+'>'+ (ready?'Cargar revisión del servidor':'Conectar servidor')+'</button><button onclick="agentAction(\'publish\')"'+(!ready||state.busy?' disabled':'')+'>Publicar datos operacionales</button><button onclick="agentAction(\'analyze\')"'+(!ai||!record||state.busy?' disabled':'')+'>Analizar con IA</button></div>'+
 (state.busy?'<p role="status" class="callout">Procesando solicitud…</p>':'')+(state.error?'<p role="alert" class="callout warning">'+esc(state.error)+'</p>':'')+
 (record?'<p class="muted">Revisión guardada: '+esc(new Date(record.updatedAt).toLocaleString('es-CL'))+' · Stock del servidor: '+record.snapshot.stock.quantity+' sacos. Publica los cambios de esta sesión antes de generar un análisis actualizado.</p>':'')+
 (!ai&&ready?'<p class="callout">La API funciona, pero el modelo generativo aún no está configurado en el servidor. Las reglas locales siguen disponibles.</p>':'')+'</section>'+
 '<section class="panel"><h2>Evidencia calculada en el servidor</h2>'+(record?(state.facts.length?state.facts.map(f=>'<div class="agent-fact"><div><b>'+esc(f.id)+'</b> · '+esc(f.description)+'</div><small>'+esc(factText(f))+' · '+esc(agentOwners[f.area])+'</small></div>').join(''):'<p>No se detectaron restricciones con las reglas actuales.</p>'):'<p class="muted">Publica o carga una revisión para consultar las señales verificables.</p>')+'</section>'+
 '<section class="panel"><div class="sectionhead"><h2>Recomendaciones generativas</h2>'+badge(state.result?'OpenAI · revisión #'+state.result.revision:'Pendiente',state.result?'success':'')+'</div>'+
 (state.result?'<p>'+esc(state.result.summary)+'</p>'+state.result.actions.map(a=>'<article class="agent-action"><div class="row"><strong>'+esc(agentOwners[a.owner])+'</strong>'+badge(a.priority,a.priority==='Alta'?'warn':'')+'</div><h3>'+esc(a.action)+'</h3><p><b>Verificar:</b> '+esc(a.verification)+'</p><small>Evidencia: '+esc(a.evidence_ids.join(', '))+'</small></article>').join('')+'<p class="callout">'+esc(state.result.limitations)+'</p><p class="muted">Modelo: '+esc(state.result.model)+' · Recomendaciones sujetas a revisión humana.</p>':'<p class="muted">No hay análisis generativo. No se muestra texto simulado como si proviniera de un modelo.</p>')+'</section>';
}
navs.admin.splice(2,0,['agent','Agente IA']);navIcons.agent='✦';
const priorAgentGeneric=generic;generic=function(){return page==='agent'&&mode==='admin'?agentPanel():priorAgentGeneric()};
render();
