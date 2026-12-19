"use strict";
const $ = id => document.getElementById(id);
const fieldNames = ["excavado","esponjamiento","acopioInicial","acopioFinal","reutilizado","guias","excavadoApto","reutilizadoApto","metaReutilizacion","fletes","disposicion","valorizacion","avance","pesoRomana","densidad"];
const wasteFields = ["material","ingresado","residuo","meta"];
const binFields = ["id","capacidad","volumen","contaminantes"];
const format = v => v === null || !Number.isFinite(v) ? "-" : new Intl.NumberFormat("es-CL",{maximumFractionDigits:1}).format(v);
const percent = v => v === null ? "-" : format(v)+"%";
const money = v => v === null ? "-" : new Intl.NumberFormat("es-CL",{style:"currency",currency:"CLP"}).format(v);
const sample = {
  project:"Obra piloto",week:"2026-W51",front:"Excavaci�n norte",
  excavado:100,esponjamiento:1.4,acopioInicial:20,acopioFinal:30,reutilizado:10,guias:135,excavadoApto:60,reutilizadoApto:10,metaReutilizacion:30,
  mermas:[{material:"Hormig�n",ingresado:100,residuo:9,meta:5},{material:"Alba�iler�a",ingresado:40,residuo:2,meta:5}],
  bateas:[{id:"B-01 Hormig�n",capacidad:20,volumen:14,contaminantes:10},{id:"B-02 Madera",capacidad:16,volumen:15,contaminantes:3}],
  fletes:500000,disposicion:200000,valorizacion:50000,avance:50,pesoRomana:200,densidad:1.5
};
const empty = {project:"",week:"",front:"",esponjamiento:1,metaReutilizacion:30,densidad:0,mermas:[],bateas:[]};
let state = null;
function makeRow(bodyId, fields, data, resultsCount) {
  const body=$(bodyId), tr=document.createElement("tr");
  fields.forEach((key,i)=>{
    const td=document.createElement("td"), input=document.createElement("input");
    input.type=i===0?"text":"number"; input.min="0"; input.step="any"; input.value=data[key]??"";
    input.setAttribute("aria-label",key); input.dataset.key=key;
    td.append(input);tr.append(td);
  });
  for(let i=0;i<resultsCount;i++){
    const td=document.createElement("td");td.className=i===resultsCount-1?"status":"result";td.dataset.result=i;td.textContent="-";tr.append(td);
  }
  const td=document.createElement("td"), btn=document.createElement("button");
  btn.type="button";btn.className="remove";btn.textContent="�";btn.setAttribute("aria-label","Eliminar fila");btn.onclick=()=>{tr.remove();update();};
  td.append(btn);tr.append(td);body.append(tr);
}
function readRows(id) {
  return [...$(id).rows].map(tr=>Object.fromEntries([...tr.querySelectorAll("input")].map(i=>[i.dataset.key,i.type==="number"&&i.value!==""?Number(i.value):i.value])));
}
function getInputs() {
  const data={project:$("project").value,week:$("week").value,front:$("front").value};
  fieldNames.forEach(k=>data[k]=$(k).value===""?"":Number($(k).value));
  data.mermas=readRows("wasteRows");data.bateas=readRows("binRows");return data;
}
function setInputs(d) {
  ["project","week","front",...fieldNames].forEach(k=>$(k).value=d[k]??0);
  $("wasteRows").replaceChildren();$("binRows").replaceChildren();
  d.mermas.forEach(r=>makeRow("wasteRows",wasteFields,r,2));
  d.bateas.forEach(r=>makeRow("binRows",binFields,r,3));
  update();
}
function show(id,value,warning=false) {$ (id).textContent=value;$(id).classList.toggle("warn",warning);}
function alertLine(message,warning=true){const a=document.createElement("div");a.className="alert"+(warning?" warning":"");a.textContent=message;$("alerts").append(a);}
function renderRows(id,rows,mapper){
  rows.forEach((r,i)=>{
    const values=mapper(r);
    [...$(id).rows[i].querySelectorAll("[data-result]")].forEach((cell,j)=>{
      cell.textContent=values[j][0];cell.classList.toggle("warn",!!values[j][1]);
    });
  });
}
function update(){
  try {
    const d=getInputs(), r=ObraMotor.calcular(d);
    state={input:d,result:r,source:"manual_demo",model_connected:false};
    $("error").hidden=true;
    show("expected",format(r.expected)+" m�",r.invalidBalance);show("gap",percent(r.gap),r.gapAlert);
    show("fill",percent(r.averageFilling),r.averageFilling!==null&&r.averageFilling<80);show("net",money(r.net));
    show("costNote",money(r.costPer)+" / m�");
    show("loose",format(r.loose)+" m�");show("balanceExpected",format(r.expected)+" m�");
    show("reuse",percent(r.reused),r.reuseAlert);show("estimatedWeight",format(r.estimatedWeight)+" t");
    show("certifiedWeight",format(r.realWeight)+" t");show("weightError",percent(r.weightError));
    renderRows("wasteRows",r.rows,x=>[[percent(x.value),x.alert],[x.inconsistent?"Revisar base":x.alert?"Sobre meta":x.value===null?"Sin base":"En rango",x.alert||x.inconsistent]]);
    renderRows("binRows",r.bins,x=>[[percent(x.filling),x.underfilled||x.overfilled],[percent(x.purity),x.contaminated],[x.overfilled?"Revisar exceso":x.underfilled&&x.contaminated?"Llenado y pureza":x.underfilled?"Subutilizada":x.contaminated?"Contaminada":"En rango",x.underfilled||x.contaminated||x.overfilled]]);
    $("alerts").replaceChildren();
    if(r.invalidBalance)alertLine("Balance inconsistente: revisa acopios, reutilizaci�n, gu�as y unidades antes de interpretar.");
    if(r.gapAlert)alertLine("Brecha volum�trica de "+percent(r.gap)+". Contrastar gu�as, levantamiento y esponjamiento antes de conciliar pagos.");
    if(r.reuseAlert)alertLine("Reutilizaci�n por debajo de la meta del proyecto. Verificar aptitud y demanda de relleno.");
    r.rows.forEach(x=>{if(x.alert||x.inconsistent)alertLine(x.material+": merma "+percent(x.value)+". Revisar atribuci�n del residuo, ingreso y presupuesto.");});
    r.bins.forEach(x=>{
      if(x.underfilled)alertLine(x.id+": batea bajo 80% de llenado. Evaluar consolidaci�n o reprogramaci�n, siempre que sea segura.");
      if(x.contaminated)alertLine(x.id+": pureza inferior a 92%. Revisar segregaci�n y condiciones de recepci�n.");
      if(x.overfilled)alertLine(x.id+": volumen estimado supera capacidad nominal. Verificar f�sicamente antes del retiro.");
    });
    if(!$("alerts").childElementCount)alertLine("No hay alertas por los umbrales configurados. Revisar calidad y completitud de los datos.",false);
    $("save").disabled=false;$("export").disabled=false;
  }catch(e){
    state=null;$("error").hidden=false;$("error").textContent=e.message;
    ["expected","gap","fill","net","costNote","loose","balanceExpected","reuse","estimatedWeight","certifiedWeight","weightError"].forEach(id=>show(id,"-"));
    $("alerts").replaceChildren();$("save").disabled=true;$("export").disabled=true;
    document.querySelectorAll("[data-result]").forEach(td=>{td.textContent="-";td.classList.remove("warn");});
  }
}
function history(){try{return JSON.parse(localStorage.getItem("tremendas.weeks")||"[]");}catch{return [];}}
function renderHistory(){
  const h=$("history");h.replaceChildren();const entries=history();
  if(!entries.length){h.textContent="No hay semanas guardadas.";return;}
  const title=document.createElement("p");title.textContent="Semanas guardadas en este equipo";h.append(title);
  entries.forEach(e=>{const b=document.createElement("button");b.className="secondary";b.textContent=e.input.week+" � "+e.input.front;b.onclick=()=>setInputs(e.input);h.append(b);});
}
$("addWaste").onclick=()=>{makeRow("wasteRows",wasteFields,{material:"Nueva partida",ingresado:0,residuo:0,meta:5},2);update();};
$("addBin").onclick=()=>{makeRow("binRows",binFields,{id:"Nueva batea",capacidad:20,volumen:0,contaminantes:0},3);update();};
$("demo").onclick=()=>setInputs(sample);
$("clear").onclick=()=>setInputs(empty);
$("save").onclick=()=>{
  if(!state)return;
  if(!state.input.project.trim()||!state.input.week||!state.input.front.trim()){alert("Especifica proyecto, semana y frente.");return;}
  const h=history(), key=state.input.project+"|"+state.input.week+"|"+state.input.front;
  const entries=h.filter(e=>e.key!==key);entries.unshift({...state,key});
  try{localStorage.setItem("tremendas.weeks",JSON.stringify(entries));renderHistory();}catch{alert("No se pudo guardar en este navegador.");}
};
$("export").onclick=()=>{
  if(!state)return;
  const blob=new Blob([JSON.stringify(state,null,2)],{type:"application/json"}),u=URL.createObjectURL(blob),a=document.createElement("a");
  a.href=u;a.download="control-semanal-"+(state.input.week||"registro")+".json";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);
};
document.addEventListener("input",e=>{if(e.target.tagName==="INPUT")update();});
setInputs(sample);renderHistory();

