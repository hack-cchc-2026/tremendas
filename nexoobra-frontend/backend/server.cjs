'use strict';
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const {cleanSnapshot,factsFor,analyse}=require('./agent.cjs');
const publicDir=path.resolve(__dirname,'../dist');
const json=(res,status,data)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(data))};
async function readBody(req){
 let length=0, chunks=[];
 for await(const chunk of req){length+=chunk.length;if(length>65536)throw Object.assign(new Error('Solicitud demasiado grande.'),{status:413});chunks.push(chunk)}
 try{return JSON.parse(Buffer.concat(chunks).toString())}catch{throw Object.assign(new Error('JSON inválido.'),{status:400})}
}
function createServer({file=path.join(__dirname,'.data','snapshot.json'),apiKey=process.env.OPENAI_API_KEY,model=process.env.OPENAI_MODEL||'gpt-4.1-mini',fetchImpl=globalThis.fetch}={}){
 let record=null,busy=false,lastAI=0;
 if(fs.existsSync(file)){const loaded=JSON.parse(fs.readFileSync(file,'utf8'));record={revision:loaded.revision,updatedAt:loaded.updatedAt,snapshot:cleanSnapshot(loaded.snapshot)}}
 const persist=next=>{fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file+'.tmp',JSON.stringify(next),{mode:0o600});fs.renameSync(file+'.tmp',file);record=next};
 return http.createServer(async(req,res)=>{
  try{
   // Reference server is intended for loopback; no cross-origin browser writes.
   if(!/^(localhost|127\.0\.0\.1)(:\d+)?$/.test(req.headers.host||''))return json(res,403,{error:'Host no autorizado para el demo local.'});
   const origin=req.headers.origin;
   if(origin&&origin!=='http://'+req.headers.host&&origin!=='https://'+req.headers.host)return json(res,403,{error:'Origen no autorizado.'});
   const url=new URL(req.url,'http://localhost'),route=url.pathname;
   if(route==='/api/health'&&req.method==='GET')return json(res,200,{status:'ok',provider:'openai',aiConfigured:!!apiKey,scope:'demo-local',contractVersion:1});
   if(route==='/api/projects/demo/snapshot'){
    if(req.method==='GET')return json(res,200,{record,facts:record?factsFor(record.snapshot):[]});
    if(req.method==='PUT'){
     const body=await readBody(req);
     if(body.expectedRevision!==(record?.revision||0))return json(res,409,{error:'Otra sesión modificó los datos. Carga la última revisión antes de publicar.',revision:record?.revision||0});
     const snapshot=cleanSnapshot(body.snapshot);
     persist({revision:(record?.revision||0)+1,updatedAt:new Date().toISOString(),snapshot});
     return json(res,200,{record,facts:factsFor(snapshot)});
    }
   }
   if(route==='/api/projects/demo/analyze'&&req.method==='POST'){
    const body=await readBody(req);
    if(!record||body.revision!==record.revision)return json(res,409,{error:'Publica o carga la revisión actual antes de analizar.'});
    if(busy||Date.now()-lastAI<2000)return json(res,429,{error:'Hay un análisis en curso o recién solicitado. Intenta nuevamente.'});
    busy=true;lastAI=Date.now();
    try{const input=record;const result=await analyse(input.snapshot,{apiKey,model,fetchImpl});return json(res,200,{revision:input.revision,...result})}finally{busy=false}
   }
   if(route.startsWith('/api/'))return json(res,404,{error:'Ruta no disponible.'});
   if(req.method!=='GET')return json(res,405,{error:'Método no permitido.'});
   const name=route==='/'?'index.html':route.slice(1);
   if(!/^[a-zA-Z0-9_.-]+$/.test(name)||!['.html','.css','.js','.png','.ico'].includes(path.extname(name)))return json(res,404,{error:'No encontrado.'});
   const target=path.join(publicDir,name);if(!fs.existsSync(target))return json(res,404,{error:'No encontrado.'});
   res.writeHead(200,{'Content-Type':{'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.png':'image/png','.ico':'image/x-icon'}[path.extname(name)],'X-Content-Type-Options':'nosniff'});fs.createReadStream(target).pipe(res);
  }catch(e){if(!res.headersSent)json(res,e.status||502,{error:e.status?e.message:'Error de conexión o procesamiento. Intenta nuevamente.'});else res.end()}
 });
}
if(require.main===module){const port=Number(process.env.PORT||8000);createServer().listen(port,'127.0.0.1',()=>console.log('NexoObra demo: http://127.0.0.1:'+port))}
module.exports={createServer};
