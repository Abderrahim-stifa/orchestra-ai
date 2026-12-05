import uuid, json, asyncio
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from .db import db, init
from .providers.core import run, ProviderFailure

app=FastAPI(title="ORCHESTRA AI API",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000","http://127.0.0.1:3000","http://tauri.localhost","tauri://localhost"],
 allow_methods=["*"],allow_headers=["*"],allow_credentials=True)

@app.on_event("startup")
def startup(): init()

class Provider(BaseModel):
    id:str; name:str; kind:str; base_url:str; model:str
    api_key:Optional[str]=None
    external:bool=True; free_tier:bool=False
    quota_remaining:Optional[float]=None; quota_source:Optional[str]=None
    priority:int=100

class Task(BaseModel):
    prompt:str
    external_data_consent:bool=False
    max_attempts:int=8
    max_seconds:int=120


@app.get("/api/setup/status")
async def setup_status():
    """Detect a local Ollama installation without requiring API keys."""
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            response = await client.get("http://127.0.0.1:11434/api/tags")
            response.raise_for_status()
            models = response.json().get("models", [])
        with db() as c:
            configured = c.execute(
                "SELECT id,name,model FROM providers WHERE kind='ollama' AND enabled=1"
            ).fetchall()
        return {
            "ollama_available": True,
            "models": [{"name": x.get("name", "")} for x in models],
            "configured": [dict(x) for x in configured],
            "needs_model": len(models) == 0,
        }
    except Exception:
        return {
            "ollama_available": False,
            "models": [],
            "configured": [],
            "needs_model": False,
        }


@app.post("/api/setup/connect-ollama")
async def connect_ollama():
    """Register the first already-downloaded local model; never downloads silently."""
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get("http://127.0.0.1:11434/api/tags")
            response.raise_for_status()
            models = response.json().get("models", [])
    except Exception:
        raise HTTPException(503, "لم نعثر على Ollama يعمل على هذا الجهاز.")
    if not models:
        raise HTTPException(409, "Ollama يعمل، لكن لا يوجد نموذج محمّل بعد.")
    model = models[0].get("name")
    if not model:
        raise HTTPException(422, "تعذر تحديد اسم النموذج المحلي.")
    with db() as c:
        c.execute(
            """INSERT OR REPLACE INTO providers
            (id,name,kind,base_url,model,api_key,external,free_tier,
             quota_remaining,quota_source,priority,enabled)
            VALUES(?,?,?,?,?,NULL,0,1,NULL,'local',0,1)""",
            ("ollama-auto", "النموذج المحلي", "ollama",
             "http://127.0.0.1:11434", model)
        )
    return {"connected": True, "model": model}


@app.get("/api/health")
def health(): return {"status":"ok","name":"ORCHESTRA AI"}

@app.get("/api/providers/catalog")
def provider_catalog():
    """Known provider integrations; credentials and account access remain user-controlled."""
    return [
        {"id":"ollama","name":"Ollama","kind":"ollama","base_url":"http://127.0.0.1:11434","model":"choose-local-model","auth":"none","free":"local; requires a downloaded model"},
        {"id":"openai","name":"OpenAI","kind":"openai_compatible","base_url":"https://api.openai.com/v1","model":"gpt-4.1-mini","auth":"api_key","free":"no guaranteed free API tier"},
        {"id":"deepseek","name":"DeepSeek","kind":"openai_compatible","base_url":"https://api.deepseek.com/v1","model":"deepseek-chat","auth":"api_key","free":"check current account credits and pricing"},
        {"id":"groq","name":"Groq","kind":"openai_compatible","base_url":"https://api.groq.com/openai/v1","model":"llama-3.3-70b-versatile","auth":"api_key","free":"rate-limited free developer tier may be available"},
        {"id":"cerebras","name":"Cerebras","kind":"openai_compatible","base_url":"https://api.cerebras.ai/v1","model":"llama3.1-8b","auth":"api_key","free":"check current developer tier"},
        {"id":"openrouter","name":"OpenRouter","kind":"openai_compatible","base_url":"https://openrouter.ai/api/v1","model":"openrouter/free","auth":"api_key","free":"free models subject to availability and limits"},
        {"id":"mistral","name":"Mistral","kind":"openai_compatible","base_url":"https://api.mistral.ai/v1","model":"mistral-small-latest","auth":"api_key","free":"check current account tier"},
        {"id":"anthropic","name":"Anthropic Claude","kind":"anthropic","base_url":"https://api.anthropic.com","model":"claude-3-5-haiku-latest","auth":"api_key","free":"no guaranteed free API tier"},
        {"id":"gemini","name":"Google Gemini","kind":"gemini","base_url":"https://generativelanguage.googleapis.com","model":"gemini-2.0-flash","auth":"api_key","free":"free quota may be available; region and model limits apply"}
    ]


@app.get("/api/providers")
def providers():
    with db() as c:
        return [dict(x) for x in c.execute(
          "SELECT id,name,kind,model,external,free_tier,quota_remaining,quota_source,enabled FROM providers ORDER BY priority")]

@app.post("/api/providers")
def add_provider(p:Provider):
    if p.external and not p.base_url.startswith("https://"):
        raise HTTPException(400,"يجب استخدام HTTPS للمزوّد الخارجي")
    with db() as c:
        c.execute("""INSERT OR REPLACE INTO providers
        (id,name,kind,base_url,model,api_key,external,free_tier,quota_remaining,quota_source,priority,enabled)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,1)""",
        (p.id,p.name,p.kind,p.base_url,p.model,p.api_key,int(p.external),int(p.free_tier),
         p.quota_remaining,p.quota_source,p.priority))
    return {"saved":True,"notice":"نسخة تجريبية: مفاتيح API تحتاج تشفيرًا قبل الإنتاج"}

@app.get("/api/tasks")
def tasks():
    with db() as c:
        return [dict(x) for x in c.execute("SELECT * FROM tasks ORDER BY created_at DESC LIMIT 50")]

@app.post("/api/tasks")
async def create_task(t:Task):
    if not t.prompt.strip(): raise HTTPException(400,"الطلب فارغ")
    tid=str(uuid.uuid4())
    with db() as c:
        c.execute("INSERT INTO tasks(id,prompt,status) VALUES(?,?,?)",(tid,t.prompt,"running"))
        ps=[dict(x) for x in c.execute("SELECT * FROM providers WHERE enabled=1")]
    available_count=len(ps)
    ps=[p for p in ps if not p["external"] or t.external_data_consent]
    ps.sort(key=lambda p:(0 if not p["external"] or p["free_tier"] else 1,
                          0 if p["quota_remaining"] is not None and p["quota_remaining"]>0 else 1,
                          p["priority"]))
    errors=[]
    # Staggered hedged execution: start the best-ranked provider immediately,
    # then launch a fallback only if the current attempt has not answered quickly.
    # This reduces idle time without firing every provider (and charging for all) at once.
    candidates=ps[:max(1,min(t.max_attempts,20))]
    timeout=max(5,min(t.max_seconds,600))
    pending={}
    next_index=0
    loop=asyncio.get_running_loop()
    next_launch=loop.time()
    deadline=loop.time()+timeout
    winner=None
    while (next_index<len(candidates) or pending) and loop.time()<deadline:
        if next_index<len(candidates) and (not pending or loop.time()>=next_launch):
            provider=candidates[next_index]
            pending[asyncio.create_task(run(provider,t.prompt))]=provider
            # First fallback is launched after a short head start; subsequent
            # fallbacks are also staggered to avoid unnecessary duplicate work.
            next_index+=1
            next_launch=loop.time()+1.25
        if not pending:
            continue
        wait_for=min(max(0.01,next_launch-loop.time()),max(0.01,deadline-loop.time())) if next_index<len(candidates) else max(0.01,deadline-loop.time())
        done,_=await asyncio.wait(set(pending),timeout=wait_for,return_when=asyncio.FIRST_COMPLETED)
        for task in done:
            provider=pending.pop(task)
            try:
                winner=(task.result(),provider["name"])
            except Exception as exc:
                errors.append({"provider":provider["name"],"error":str(exc) or "تعذر التنفيذ"})
        if winner:
            break
    for task in pending:
        task.cancel()
    if pending:
        await asyncio.gather(*pending,return_exceptions=True)
    if winner:
        result=winner[0]
        # Record the successful provider from the task result mapping.
        provider_name=winner[1]
        with db() as c:
            c.execute("INSERT INTO executions(task_id,provider,status,detail) VALUES(?,?,?,?)",
                      (tid,provider_name,"success","اكتمل"))
            c.execute("UPDATE tasks SET status='completed',result=?,provider=? WHERE id=?",
                      (result,provider_name,tid))
        return {"task_id":tid,"status":"completed","provider":provider_name,"result":result}
    if not errors:
        errors.append({"error":"انتهت المهلة المحددة للتنفيذ"})
    with db() as c:
        for error in errors:
            c.execute("INSERT INTO executions(task_id,provider,status,detail) VALUES(?,?,?,?)",
                      (tid,error.get("provider","مزوّد غير محدد"),"failed",error["error"]))
        c.execute("UPDATE tasks SET status='failed',error=? WHERE id=?",
                  (json.dumps(errors,ensure_ascii=False),tid))
    return {"task_id":tid,"status":"failed","errors":errors,
            "message":"تعذّر إكمال المهمة عبر الموارد المتاحة."}

@app.get("/api/tasks/{tid}")
def task_detail(tid:str):
    with db() as c:
        t=c.execute("SELECT * FROM tasks WHERE id=?",(tid,)).fetchone()
        logs=c.execute("SELECT * FROM executions WHERE task_id=?",(tid,)).fetchall()
    if not t: raise HTTPException(404,"المهمة غير موجودة")
    return {"task":dict(t),"executions":[dict(x) for x in logs]}

@app.post("/api/tasks/{tid}/stop")
def stop(tid:str):
    with db() as c:
        cur=c.execute("UPDATE tasks SET status='stopped' WHERE id=? AND status IN ('running','waiting')",(tid,))
        if not cur.rowcount: raise HTTPException(404,"المهمة غير قابلة للإيقاف")
    return {"stopped":True}
