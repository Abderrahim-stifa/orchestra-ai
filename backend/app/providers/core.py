import httpx
class ProviderFailure(Exception):
    pass

async def run(p, prompt):
    kind=p["kind"]
    base=p["base_url"].rstrip("/")
    model=p["model"]
    key=p.get("api_key")
    if kind == "ollama":
        async with httpx.AsyncClient(timeout=180) as h:
            r=await h.post(base+"/api/generate",json={"model":model,"prompt":prompt,"stream":False})
            r.raise_for_status()
            return r.json()["response"]
    if not key:
        raise ProviderFailure("مفتاح API غير مضبوط")
    async with httpx.AsyncClient(timeout=90) as h:
        if kind == "anthropic":
            r=await h.post(base+"/v1/messages",headers={
                "x-api-key":key,"anthropic-version":"2023-06-01",
                "content-type":"application/json"
            },json={"model":model,"max_tokens":4096,"messages":[{"role":"user","content":prompt}]})
            if r.status_code==429: raise ProviderFailure("حصة Claude مستنفدة أو تجاوز حد الطلبات (429)")
            r.raise_for_status()
            return "\n".join(x.get("text","") for x in r.json().get("content",[]) if x.get("type")=="text")
        if kind == "gemini":
            url=f"{base}/v1beta/models/{model}:generateContent"
            r=await h.post(url,params={"key":key},json={"contents":[{"parts":[{"text":prompt}]}]})
            if r.status_code==429: raise ProviderFailure("حصة Gemini مستنفدة أو تجاوز حد الطلبات (429)")
            r.raise_for_status()
            parts=r.json().get("candidates",[{}])[0].get("content",{}).get("parts",[])
            return "\n".join(x.get("text","") for x in parts)
        r=await h.post(base+"/chat/completions",headers={"Authorization":"Bearer "+key},
            json={"model":model,"messages":[{"role":"user","content":prompt}]})
        if r.status_code==429: raise ProviderFailure("حصة المزوّد مستنفدة أو تجاوز حد الطلبات (429)")
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
