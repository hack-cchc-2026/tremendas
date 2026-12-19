const assert = require("node:assert/strict");
const {calcular} = require("./motor");
const sample = {
  excavado:100, esponjamiento:1.4, acopioInicial:20, acopioFinal:30, reutilizado:10,
  guias:135, excavadoApto:60, reutilizadoApto:10, metaReutilizacion:30,
  mermas:[{material:"Hormig�n",ingresado:100,residuo:9,meta:5}],
  bateas:[{id:"B01",capacidad:20,volumen:14,contaminantes:10}],
  fletes:500000, disposicion:200000, valorizacion:50000, avance:50,
  pesoRomana:200, densidad:1.5
};
const r=calcular(sample);
assert.equal(r.loose,140);
assert.equal(r.expected,120);
assert.equal(r.gap,12.5);
assert.equal(r.gapAlert,true);
assert.equal(r.rows[0].alert,true);
assert.equal(r.bins[0].filling,70);
assert.equal(r.bins[0].purity,90);
assert.equal(r.net,650000);
assert.equal(r.costPer,13000);
assert.equal(calcular({...sample,avance:0}).costPer,null);
assert.equal(calcular({...sample,acopioFinal:200}).invalidBalance,true);
assert.throws(()=>calcular({...sample,esponjamiento:0}));
assert.throws(()=>calcular({...sample,reutilizadoApto:80}));
console.log("13 verificaciones del motor aprobadas.");

