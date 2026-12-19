'use strict';
const rules = require('../dist/rules.js');
const IDS = ['F','E','I','P','T'];
const NAMES = {F:'Fundaciones',E:'Estructura',I:'Instalaciones',P:'Pintura',T:'Terminaciones'};
const OWNER = ['cost','plan','prev','admin'];
const int=(v,min,max)=>Number.isInteger(v)&&v>=min&&v<=max;
function fail(msg){const e=new Error(msg);e.status=400;throw e}
function cleanSnapshot(raw){
  if(!raw||typeof raw!=='object')fail('Datos operacionales requeridos.');
  const {stock,crew,order,activities,incidents}=raw;
  if(!stock||!int(stock.quantity,0,1000000)||!int(stock.daily,1,100000)||!int(stock.lead,0,365)||!int(stock.reserve,0,365))fail('Stock inválido.');
  if(!crew||!int(crew.required,1,10000)||!int(crew.present,0,10000)||!int(crew.qualifiedAvailable,0,10000)||!IDS.includes(crew.stage))fail('Cuadrilla inválida.');
  if(!order||!int(order.daysToNeed,0,365)||!int(order.daysToDelivery,0,365)||typeof order.received!=='boolean'||!IDS.includes(order.stage))fail('Pedido inválido.');
  if(!Array.isArray(activities)||activities.length!==5||new Set(activities.map(a=>a?.id)).size!==5||!activities.every(a=>a&&IDS.includes(a.id)&&int(a.actual,0,100)&&int(a.plan,0,100)))fail('Actividades inválidas.');
  if(!Array.isArray(incidents)||incidents.length>100||!incidents.every(i=>i&&int(i.id,1,Number.MAX_SAFE_INTEGER)&&IDS.includes(i.stage)&&['material','equipment','quality'].includes(i.type)))fail('Incidentes operacionales inválidos.');
  if(new Set(incidents.map(i=>i.id)).size!==incidents.length)fail('Identificadores duplicados.');
  return {stock:{quantity:stock.quantity,daily:stock.daily,lead:stock.lead,reserve:stock.reserve},crew:{required:crew.required,present:crew.present,qualifiedAvailable:crew.qualifiedAvailable,stage:crew.stage},order:{daysToNeed:order.daysToNeed,daysToDelivery:order.daysToDelivery,received:order.received,stage:order.stage},activities:activities.map(({id,actual,plan})=>({id,actual,plan})),incidents:incidents.map(({id,stage,type})=>({id,stage,type}))};
}
function factsFor(snapshot){
 const s=cleanSnapshot(snapshot), facts=[];
 const stock=rules.stockRisk(s.stock);
 if(stock.risk)facts.push({id:'STOCK',area:'cost',stage:'E',evidence:{...s.stock,...stock},description:'Cobertura de cemento inferior al plazo más reserva; estimación con consumo constante.'});
 const crew=rules.crewRisk(s.crew);if(crew.risk)facts.push({id:'CREW',area:'plan',stage:s.crew.stage,evidence:{...s.crew,...crew},description:'Dotación inferior a la requerida; candidatos no equivale a asignación confirmada.'});
 const order=rules.supplierRisk(s.order);if(order.risk)facts.push({id:'ORDER',area:'cost',stage:s.order.stage,evidence:{...s.order,...order},description:'La fecha estimada de entrega excede la fecha de necesidad.'});
 for(const a of s.activities)if(a.plan-a.actual>=10)facts.push({id:'ADV-'+a.id,area:'plan',stage:a.id,evidence:{name:NAMES[a.id],...a,delta:a.plan-a.actual},description:'Brecha de avance planificado frente a real; no equivale a días de atraso.'});
 for(const i of s.incidents)facts.push({id:'INC-'+i.id,area:i.type==='equipment'?'prev':i.type==='quality'?'plan':'cost',stage:i.stage,evidence:i,description:'Reporte operacional pendiente; impacto aún no confirmado.'});
 return facts;
}
const actionSchema={type:'object',additionalProperties:false,required:['evidence_ids','action','owner','priority','verification'],properties:{evidence_ids:{type:'array',items:{type:'string'}},action:{type:'string'},owner:{type:'string',enum:OWNER},priority:{type:'string',enum:['Alta','Media','Baja']},verification:{type:'string'}}};
const schema={type:'object',additionalProperties:false,required:['summary','actions','limitations'],properties:{summary:{type:'string'},actions:{type:'array',items:actionSchema},limitations:{type:'string'}}};
function validateAnalysis(result,facts){
 const error=()=>{throw Object.assign(new Error('La IA devolvió una respuesta inválida o sin evidencia verificable.'),{status:502})};
 const str=(x)=>typeof x==='string'&&x.trim().length>0&&x.length<2000;
 if(!result||!str(result.summary)||!str(result.limitations)||!Array.isArray(result.actions)||result.actions.length>8||(!facts.length&&result.actions.length))error();
 for(const a of result.actions){
  if(!a||!str(a.action)||!str(a.verification)||!OWNER.includes(a.owner)||!['Alta','Media','Baja'].includes(a.priority)||!Array.isArray(a.evidence_ids)||!a.evidence_ids.length||!a.evidence_ids.every(id=>facts.some(f=>f.id===id)))error();
 }
 return {summary:result.summary,actions:result.actions.map(({evidence_ids,action,owner,priority,verification})=>({evidence_ids,action,owner,priority,verification})),limitations:result.limitations};
}
async function analyse(snapshot,{apiKey,model='gpt-4.1-mini',fetchImpl=globalThis.fetch}={}){
 if(!apiKey)throw Object.assign(new Error('IA no configurada: el administrador del servidor debe definir OPENAI_API_KEY.'),{status:503});
 const facts=factsFor(snapshot);
 const response=await fetchImpl('https://api.openai.com/v1/responses',{method:'POST',headers:{Authorization:'Bearer '+apiKey,'Content-Type':'application/json'},signal:AbortSignal.timeout(35000),body:JSON.stringify({
  model,store:false,max_output_tokens:2400,
  instructions:'Eres un asistente de coordinación de obra en Chile. Usa exclusivamente la evidencia estructurada suministrada. Escribe en español claro. No inventes plazos, costos, causas, datos ni afirmes que habrá una paralización. Prioriza hasta 8 acciones viables y cita sus identificadores exactos. Si no hay hechos de riesgo, devuelve actions vacío. Sugiere responsable y cómo verificar. No autorices compras, cambios de programación, reasignaciones, calificación de accidentes ni operación de equipo; todo requiere revisión humana. No uses datos médicos. Explicita incertidumbre y alcance de datos simulados.',
  input:JSON.stringify({facts,context:'Prototipo de demostración, no datos validados de terreno.'}),
  text:{format:{type:'json_schema',name:'nexoobra_analysis',strict:true,schema}}
 })});
 if(!response.ok)throw Object.assign(new Error('El proveedor de IA no pudo completar el análisis.'),{status:response.status===429?429:502});
 const body=await response.json();
 if(body.status!=='completed')throw Object.assign(new Error('Análisis de IA incompleto.'),{status:502});
 const output=body.output?.flatMap(x=>x.content||[]).filter(x=>x.type==='output_text').map(x=>x.text).join('');
 let parsed;try{parsed=JSON.parse(output)}catch{throw Object.assign(new Error('Respuesta de IA no interpretable.'),{status:502})}
 return {source:'openai',model:body.model||model,facts,...validateAnalysis(parsed,facts)};
}
module.exports={cleanSnapshot,factsFor,validateAnalysis,analyse};
