/* Motor determinista: todas las cantidades volum�tricas se expresan en m�. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.ObraMotor = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  const number = (v, name) => {
    if (v === "" || v === null || v === undefined || !Number.isFinite(Number(v)) || Number(v) < 0)
      throw Error("Revisa " + name + ": debe ser un n�mero no negativo.");
    return Number(v);
  };
  const rate = (a, b) => b > 0 ? 100 * a / b : null;
  function calcular(d) {
    const n = (k) => number(d[k], k);
    const loose = n("excavado") * n("esponjamiento");
    if (n("esponjamiento") <= 0) throw Error("El factor de esponjamiento debe ser mayor que cero.");
    const expected = loose + n("acopioInicial") - n("acopioFinal") - n("reutilizado");
    const gap = expected > 0 ? rate(n("guias") - expected, expected) : null;
    const apto = n("excavadoApto");
    if (apto > loose) throw Error("El volumen apto suelto no puede superar el volumen excavado suelto.");
    const reused = rate(n("reutilizadoApto"), apto);
    if (n("reutilizadoApto") > apto || n("reutilizadoApto") > n("reutilizado"))
      throw Error("Reutilizaci�n del material apto de esta semana supera el volumen disponible o reutilizado total.");
    const rows = d.mermas.map((r) => {
      const input = number(r.ingresado, "material ingresado");
      const waste = number(r.residuo, "residuo");
      const target = number(r.meta, "meta de merma");
      if (target > 100) throw Error("La meta de merma debe estar entre 0 y 100%.");
      const value = rate(waste, input);
      return {...r, value, alert: value !== null && value > target + 2, inconsistent: waste > input};
    });
    const bins = d.bateas.map((b) => {
      const cap = number(b.capacidad, "capacidad de batea");
      const vol = number(b.volumen, "volumen de batea");
      const impurity = number(b.contaminantes, "contaminantes");
      if (cap === 0 || impurity > 100) throw Error("Capacidad positiva y contaminantes entre 0 y 100%.");
      const filling = rate(vol, cap), purity = 100 - impurity;
      return {...b, filling, purity, underfilled: filling < 80, contaminated: purity < 92, overfilled: filling > 100};
    });
    const net = n("fletes") + n("disposicion") - n("valorizacion");
    const advance = n("avance");
    const costPer = advance > 0 ? net / advance : null;
    const realWeight = n("pesoRomana");
    const estimatedWeight = n("guias") * n("densidad");
    const weightError = realWeight > 0 ? rate(estimatedWeight - realWeight, realWeight) : null;
    if (n("metaReutilizacion") > 100) throw Error("Meta de reutilizaci�n entre 0 y 100%.");
    return {
      loose, expected, gap, reused, rows, bins, net, costPer, realWeight,
      estimatedWeight, weightError,
      gapAlert: gap !== null && Math.abs(gap) > 10,
      invalidBalance: expected < 0 || (expected === 0 && n("guias") > 0),
      reuseAlert: reused !== null && reused < n("metaReutilizacion"),
      averageFilling: rate(bins.reduce((s,b)=>s+Number(b.volumen),0),bins.reduce((s,b)=>s+Number(b.capacidad),0)),
      underfilled: bins.filter(b=>b.underfilled).length,
      contaminated: bins.filter(b=>b.contaminated).length
    };
  }
  return {calcular};
});

