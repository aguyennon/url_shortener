from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from db import init_db, save_url, get_url
from pydantic import BaseModel
from signer import make_code, read_code
from lru_cache import LRUCache
from rate_limiter import RateLimiter
from heap import top_k
from clicks import ClickTracker

rl = RateLimiter(100, 60)
cache = LRUCache(1000)
app = FastAPI()
init_db()
tracker = ClickTracker(20)




def _request_and_raise(request: Request):
    ip = request.client.host # get ip from address it came from

    if not rl.allow(ip):
        raise HTTPException(status_code=429, detail="Too many requests.")


@app.get("/health")
def health():
    return {"status": "ok"}


class ShortenReq(BaseModel):
    long_url: str


@app.post("/shorten")
def shorten(body: ShortenReq, request: Request): # direct to use the class
    _request_and_raise(request)

    url_id = save_url(body.long_url)
    code = make_code(url_id)

    return {"code": code, "short_url": f"http://127.0.0.1:8000/{code}"}


@app.get("/stats")
def stats():
    total_hits = cache.hits
    total_misses = cache.misses
    entries = len(cache.map) # number of entries cached currently
    total_lookups = total_hits + total_misses
    hit_ratio = (total_hits / total_lookups) if total_lookups else 0.0
    rounded_ratio = round(hit_ratio, 2)

    return {"hits": total_hits, "misses": total_misses, "current_entries": entries, "hit_ratio": rounded_ratio, "click_counts": tracker.totals}
    

@app.get("/top")
def get_top():
    top_counts = top_k(tracker.totals, 10)

    top_links = []
    for clicks, url_id in top_counts:
        top_links.append(
            {
            "code": make_code(url_id), 
            "clicks": clicks
            }
        )

    return top_links
        


@app.get("/{code}")
def code_getter(code: str, request: Request):
    _request_and_raise(request)

    url_id = read_code(code)
    if url_id is None:
        raise HTTPException(status_code=404, detail="Short link not found.")

    long_url = cache.get(url_id) # reads from memory
    if long_url is None:
        long_url = get_url(url_id) # reads from db
        if long_url is None:
            raise HTTPException(status_code=404, detail="Short link not found.")
        
        cache.put(url_id, long_url)

    tracker.record(url_id)
    return RedirectResponse(long_url)



