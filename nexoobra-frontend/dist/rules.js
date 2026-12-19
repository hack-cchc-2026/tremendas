// Deterministic, auditable decision rules. No external AI or provider requests.
const NexoRules = (() => {
  function stockRisk(stock) {
    const {quantity,daily,lead,reserve}=stock;
    if (![quantity,daily,lead,reserve].every(Number.isFinite) || Math.min(quantity,lead,reserve)<0 || daily<=0) return null;
    const coverage=quantity/daily, target=Math.ceil(daily*(lead+reserve));
    return {coverage,target,shortfall:Math.max(0,target-quantity),gap:Math.max(0,lead-coverage),risk:quantity<target};
  }
  function fromReport(r,stages){
    const s=stages.find(x=>x.id===r.stage);if(!s)return null;
    const common={key:'report-'+r.id,stage:s.id,source:'Reporte #'+r.id};
    if (['material','equipment','quality'].includes(r.type)){
      const details={
        material:['Pérdida de material','cost','Conciliar inventario y confirmar disponibilidad de reposición.'],
        equipment:['Falla de equipo','prev','Aislar el equipo cuando corresponda y coordinar revisión con mantenimiento. Confirmar disponibilidad antes de liberar.'],
        quality:['No conformidad','plan','Revisar el defecto con calidad y confirmar corrección antes de liberar la actividad.']
      }[r.type];
      return {...common,title:details[0]+' · '+s.name,owner:details[1],priority:r.type==='equipment'?'Alta':'Media',rule:details[2],evidence:'Reporte operacional recibido. Verificar si impide la ejecución.'};
    }
    if(r.type==='advance'&&Number.isFinite(r.progress)&&s.plan-r.progress>=10) return {...common,title:'Desviación de avance · '+s.name,owner:'plan',priority:'Media',rule:'Contrastar el avance reportado y definir una acción de recuperación con la cuadrilla.',evidence:'Reporte: '+r.progress+'% real frente a '+s.plan+'% planificado; posible brecha de '+(s.plan-r.progress)+' p.p.'};
    // Medical and personal accident data stay in the existing private-role review UI.
    return null;
  }
  function crewRisk(crew){
    const {required,present,qualifiedAvailable}=crew;
    if(![required,present,qualifiedAvailable].every(Number.isInteger)||required<=0||present<0||qualifiedAvailable<0)return null;
    const missing=Math.max(0,required-present), candidates=Math.min(missing,qualifiedAvailable);
    return {missing,candidates,unfilled:missing-candidates,risk:missing>0};
  }
  function supplierRisk(order){
    const daysToNeed=Number(order.daysToNeed),daysToDelivery=Number(order.daysToDelivery);
    if(![daysToNeed,daysToDelivery].every(Number.isFinite)||Math.min(daysToNeed,daysToDelivery)<0)return null;
    const delay=order.received?0:Math.max(0,daysToDelivery-daysToNeed);
    return {delay,risk:delay>0};
  }
  return {stockRisk,fromReport,crewRisk,supplierRisk};
})();
if(typeof module!=='undefined') module.exports=NexoRules;
