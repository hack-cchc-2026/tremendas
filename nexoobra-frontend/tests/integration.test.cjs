const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {cleanSnapshot,factsFor,analyse}=require('../backend/agent.cjs');
const {createServer}=require('../backend/server.cjs');
const snapshot={stock:{quantity:240,daily:80,lead:4,reserve:1},crew:{required:12,present:8,qualifiedAvailable:3,stage:'I'},order:{daysToNeed:2,daysToDelivery:5,received:false,stage:'I'},activities:['F','E','I','P','T'].map(id=>({id,actual:50,plan:60})),incidents:[{id:101,stage:'E',type:'equipment'}]};
const valid={summary:'Faltante detectado.',actions:[{evidence_ids:['STOCK'],action:'Confirmar reposición.',owner:'cost',priority:'Alta',verification:'Revisar recepción.'}],limitations:'Demostración; requiere revisión.'};
const mocked=(output=valid)=>async(url,opts)=>{
 assert.equal(url,'https://api.openai.com/v1/responses');
 const body=JSON.parse(opts.body);assert.equal(body.store,false);assert.equal(body.text.format.strict,true);assert.match(body.input,/"STOCK"/);assert.doesNotMatch(body.input,/INFORMACIÓN MÉDICA/);
 return new Response(JSON.stringify({status:'completed',model:'test-model',output:[{content:[{type:'output_text',text:JSON.stringify(output)}]}]}),{status:200});
};
test('snapshot: allowlist excludes medical, personal data and free text',()=>{
 const r=cleanSnapshot({...snapshot,medical:'INFORMACIÓN MÉDICA',incidents:[{...snapshot.incidents[0],desc:'INFORMACIÓN MÉDICA'}]});
 assert.doesNotMatch(JSON.stringify(r),/INFORMACIÓN MÉDICA/);
 assert.throws(()=>cleanSnapshot({...snapshot,incidents:[{id:1,stage:'E',type:'medical'}]}));
});
test('snapshot: rejects invalid bounds and duplicate activities',()=>{
 assert.throws(()=>cleanSnapshot({...snapshot,stock:{...snapshot.stock,daily:0}}));
 assert.throws(()=>cleanSnapshot({...snapshot,activities:snapshot.activities.map(x=>({...x,id:'E'}))}));
});
test('facts: predictable results',()=>{
 const f=factsFor(snapshot);assert.equal(f.find(f=>f.id==='STOCK').evidence.shortfall,160);assert.equal(f.find(f=>f.id==='CREW').evidence.unfilled,1);assert.equal(f.find(f=>f.id==='ORDER').evidence.delay,3);
});
test('provider: structured response accepted only with valid evidence',async()=>{
 const a=await analyse(snapshot,{apiKey:'test-only',fetchImpl:mocked()});assert.equal(a.source,'openai');assert.equal(a.actions[0].evidence_ids[0],'STOCK');
 await assert.rejects(analyse(snapshot,{apiKey:'test-only',fetchImpl:mocked({...valid,actions:[{...valid.actions[0],evidence_ids:['MADE-UP']}]})}),/evidencia/);
});
test('provider: no key or unavailable provider is explicit',async()=>{
 await assert.rejects(analyse(snapshot,{}),e=>e.status===503);
 await assert.rejects(analyse(snapshot,{apiKey:'test-only',fetchImpl:async()=>new Response('',{status:429})}),e=>e.status===429);
});
test('provider: refuses incomplete output',async()=>assert.rejects(analyse(snapshot,{apiKey:'test-only',fetchImpl:async()=>new Response(JSON.stringify({status:'incomplete'}))}),e=>e.status===502));
test('HTTP: static frontend, data synchronization, conflicts, AI and persistence',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'nexo-')),file=path.join(dir,'snapshot.json');
 const server=createServer({file,apiKey:'test-only',fetchImpl:mocked()});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const base='http://127.0.0.1:'+server.address().port,request=(url,method='GET',body)=>fetch(base+url,{method,headers:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)});
 try{
  assert.match(await (await request('/')).text(),/agent-ui.js/);
  assert.equal((await (await request('/api/health')).json()).aiConfigured,true);
  const endpoint='/api/projects/demo/snapshot';
  assert.equal((await (await request(endpoint)).json()).record,null);
  const published=await request(endpoint,'PUT',{expectedRevision:0,snapshot});assert.equal(published.status,200);assert.equal((await published.json()).record.revision,1);
  assert.equal((await request(endpoint,'PUT',{expectedRevision:0,snapshot})).status,409);
  assert.equal((await request('/api/projects/demo/analyze','POST',{revision:0})).status,409);
  const result=await request('/api/projects/demo/analyze','POST',{revision:1});assert.equal(result.status,200);assert.equal((await result.json()).source,'openai');
  assert.equal((await request('/api/projects/demo/analyze','POST',{revision:1})).status,429);
  assert.equal(JSON.parse(fs.readFileSync(file)).revision,1);
  assert.equal((await fetch(base+endpoint,{headers:{Origin:'https://external.invalid'}})).status,403);
  assert.equal((await request('/backend/.env')).status,404);
 }finally{await new Promise(r=>server.close(r));fs.rmSync(dir,{recursive:true,force:true})}
});
