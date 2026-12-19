"""Mismo proveedor y variable de entorno que Costos; sugerencias no ejecutables."""
import json
import os
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from comun.plan_diario import contexto_ia

PROMPT="""Actúa como planificador de obras en Chile. Se te entrega una propuesta determinista por bloques AM/PM, con datos agregados y tareas numeradas. Explica en español cómo mitigar la pérdida de capacidad: prioriza tareas críticas ya liberadas, identifica cuándo pedir refuerzo competente, coordinar materiales o reprogramar. No inventes horas, rendimientos, días de atraso ni ahorros. No sugieras trabajar bajo dotación mínima, cambiar especialidades sin certificación, suprimir descansos ni controles de seguridad, ni ejecutar actividades bloqueadas. No autorices trabajo ni modifiques las asignaciones. Devuelve 3–5 acciones breves numeradas que indiquen qué tarea revisar y con quién validar (Planificación, Dirección, Costos, Prevención). Si no hay brechas, propone seguimiento."""
def analizar(plan,opener=urlopen):
    key=os.environ.get("OPENAI_API_KEY","").strip()
    if not key:raise ValueError("IA no configurada en este equipo; disponible el plan local.")
    payload=dict(model=os.environ.get("OPENAI_MODEL","gpt-5-mini"),store=False,
                 instructions=PROMPT,input=json.dumps(contexto_ia(plan)),max_output_tokens=1200)
    req=Request("https://api.openai.com/v1/responses",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST")
    try:
        with opener(req,timeout=35) as res:r=json.loads(res.read())
        if r.get("status")!="completed":raise ValueError("IA: respuesta incompleta.")
        texto="\n".join(c["text"] for o in r.get("output",[]) if o.get("type")=="message" for c in o.get("content",[]) if c.get("type")=="output_text").strip()
        if not texto:raise ValueError("IA no generó recomendaciones.")
        return texto[:6000]
    except HTTPError as e:raise ValueError(f"IA no disponible (HTTP {e.code}). Revisa acceso y saldo.") from None
    except (URLError,OSError,TimeoutError):raise ValueError("IA sin conexión; usa el plan local.") from None
