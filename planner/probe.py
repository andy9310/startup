# planner/probe.py
import httpx, re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def detect_signals(html):
    soup = BeautifulSoup(html, "lxml")
    signals = {
        "jsonld_product": bool(re.search(r'"@type"\s*:\s*"(?:Product|ProductGroup)"', html, re.I)),
        "opengraph": bool(soup.select("meta[property^='og:']")),
        "nutrition_table": bool(soup.find(text=re.compile("Nutrition", re.I))),
        "ingredients": bool(soup.find(text=re.compile("Ingredients", re.I))),
        "has_h1": bool(soup.select_one("h1")),
        "links_examples": [a.get("href") for a in soup.select("a[href]")[:10]],
        "title": (soup.title.get_text(strip=True) if soup.title else None)
    }
    return signals

def run_probe(sites, max_pages_probe=12):
    out = []
    with httpx.Client(follow_redirects=True, headers={"User-Agent":"BABI-Probe/1.0"}) as client:
        for s in sites:
            reps = 0
            queue = [s]
            visited = set()
            site_res = {"site": s, "samples": []}
            while queue and reps < max_pages_probe:
                u = queue.pop(0)
                if u in visited: 
                    continue
                visited.add(u)
                try:
                    r = client.get(u, timeout=10)
                    if r.status_code >= 400: 
                        continue
                    sig = detect_signals(r.text)
                    site_res["samples"].append({"url": u, "signals": sig})
                    reps += 1
                    soup = BeautifulSoup(r.text, "lxml")
                    for a in soup.select("a[href]"):
                        href = urljoin(u, a.get("href"))
                        if urlparse(href).netloc == urlparse(s).netloc and len(queue) < max_pages_probe*3:
                            if any(k in href.lower() for k in ["/product","/products","/where","/contact","/shop","/drink"]):
                                queue.append(href)
                except Exception:
                    continue
            out.append(site_res)
    return out
