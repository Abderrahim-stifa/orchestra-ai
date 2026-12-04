import httpx
class ProviderFailure(Exception):
    pass
async def run(p, prompt):
    if p["kind"] == "ollama":
        async with httpx.AsyncClient(timeout=120) as h:
            r = await h.post(p["base_url"].rstrip("/")+"/api/generate",
                json={"model":p["model"],"prompt":prompt,"stream":False})
            r.raise_for_status()
            return r.json()["response"]
    if not p.get("api_key"):
        raise ProviderFailure("مفتاح API غير مضبوط")
    async with httpx.AsyncClient(timeout=60) as h:
        r = await h.post(p["base_url"].rstrip("/")+"/chat/completions",
            headers={"Authorization":"Bearer "+p["api_key"]},
            json={"model":p["model"],"messages":[{"role":"user","content":prompt}]})
        if r.status_code == 429:
            raise ProviderFailure("حد استخدام أو حصة (HTTP 429)")
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
