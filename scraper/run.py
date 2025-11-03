#!/usr/bin/env python3
import os, json, re, argparse, time, sys, io, random
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse
import httpx
import pandas as pd
from bs4 import BeautifulSoup

# ========== 設定 ==========
UA = "BABI-MarketDev-Scraper/1.0 (+contact: your-email@example.com)"
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ========== 小工具 ==========
def same_site(u, base): return urlparse(u).netloc == urlparse(base).netloc
def ts_utc(): return datetime.now(timezone.utc).isoformat()

def load_env():
    # 只用標準環境變數；若你用 dotenv，可自行加載
    return {
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "OPENAI_MODEL": os.getenv("OPENAI_MODEL", DEFAULT_MODEL),
        "AZURE_OPENAI_ENDPOINT": os.getenv("AZURE_OPENAI_ENDPOINT"),
        "AZURE_OPENAI_API_KEY": os.getenv("AZURE_OPENAI_API_KEY"),
        "AZURE_OPENAI_DEPLOYMENT": os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    }

# ========== Probe：快速取樣偵測 ==========
def detect_signals(html):
    soup = BeautifulSoup(html, "lxml")
    return {
        "jsonld_product": bool(re.search(r'"@type"\s*:\s*"(?:Product|ProductGroup)"', html, re.I)),
        "opengraph": bool(soup.select("meta[property^='og:']")),
        "has_h1": bool(soup.select_one("h1")),
        "title": (soup.title.get_text(strip=True) if soup.title else None),
        "links_examples": [a.get("href") for a in soup.select("a[href]")[:8]],
    }

def run_probe(sites, max_pages=10, timeout=10):
    out = []
    with httpx.Client(follow_redirects=True, headers={"User-Agent": UA}) as client:
        for s in sites:
            base = f"{urlparse(s).scheme}://{urlparse(s).netloc}"
            queue = [s]
            seen = set()
            samples = []
            while queue and len(samples) < max_pages:
                u = queue.pop(0)
                if u in seen: continue
                seen.add(u)
                try:
                    r = client.get(u, timeout=timeout)
                    if r.status_code >= 400: continue
                    sig = detect_signals(r.text)
                    samples.append({"url": u, "signals": sig})
                    soup = BeautifulSoup(r.text, "lxml")
                    for a in soup.select("a[href]"):
                        href = urljoin(u, a.get("href"))
                        if same_site(href, base) and any(k in href.lower() for k in ["/product","/products","/shop","/where","/contact"]):
                            if len(queue) < max_pages*3:
                                queue.append(href)
                except Exception:
                    continue
            out.append({"site": s, "samples": samples})
    return out

# ========== LLM：OpenAI / Azure OpenAI ==========
def build_prompt(brand_brief, sites, probe, schema):
    return f"""You are a data extraction planner for market development.
Return ONLY valid JSON following the given SCHEMA.

BRAND_BRIEF:
{brand_brief}

SITES:
{json.dumps(sites, indent=2)}

PROBE_SUMMARY:
{json.dumps(probe, ensure_ascii=False, indent=2)[:12000]}

SCHEMA:
{schema}
"""

PLAN_SCHEMA = {
  "project":"string",
  "version":"string(ISO date)",
  "sites":[
    {
      "base":"https://example.com",
      "crawl":{
        "allowed_path_patterns":["/products","/product","/where-to-buy","/contact"],
        "deny_path_patterns":["/cart","/account","/privacy","/terms"],
        "max_pages":200,"rate_limit_rps":1.5,"use_sitemap":True,
        "pagination_hints":["?page=","/page/"]
      },
      "fields":[
        {"name":"brand","priority":"must","strategies":[{"type":"jsonld","path":"brand.name"},{"type":"constant","value":"<Brand>"}]},
        {"name":"product_name","priority":"must","strategies":[{"type":"jsonld","path":"name"},{"type":"css_text","selector":"h1, .product-title"}]}
      ],
      "contacts":{"contact_email_selectors":["a[href^='mailto:']"],"contact_form_paths":["/contact","/wholesale"]},
      "compliance":{"respect_robots":True,"delay_seconds_range":[0.5,1.2],"user_agent":"BABI-MarketDev-Scraper/1.0"}
    }
  ],
  "score_thresholds":{"field_coverage_min":0.6,"record_completeness_min":0.5}
}

def call_openai_json(prompt, env):
    from openai import OpenAI
    client = OpenAI(api_key=env["OPENAI_API_KEY"])
    resp = client.chat.completions.create(
        model=env["OPENAI_MODEL"] or "gpt-4o-mini",
        messages=[
            {"role":"system","content":"You must return ONLY valid JSON."},
            {"role":"user","content":prompt}
        ],
        temperature=0.2,
        response_format={"type":"json_object"}
    )
    return json.loads(resp.choices[0].message.content)

def call_azure_openai_json(prompt, env):
    from openai import AzureOpenAI
    client = AzureOpenAI(
        azure_endpoint=env["AZURE_OPENAI_ENDPOINT"],
        api_key=env["AZURE_OPENAI_API_KEY"],
        api_version="2024-08-01-preview"
    )
    resp = client.chat.completions.create(
        model=env["AZURE_OPENAI_DEPLOYMENT"],
        messages=[
            {"role":"system","content":"You must return ONLY valid JSON."},
            {"role":"user","content":prompt}
        ],
        temperature=0.2,
        response_format={"type":"json_object"}
    )
    return json.loads(resp.choices[0].message.content)

def generate_plan(brand_brief, sites, provider="openai"):
    env = load_env()
    probe = run_probe(sites, max_pages=10)
    schema = json.dumps(PLAN_SCHEMA, ensure_ascii=False, indent=2)
    prompt = build_prompt(brand_brief, sites, probe, schema)
    if provider == "azure":
        plan = call_azure_openai_json(prompt, env)
    else:
        plan = call_openai_json(prompt, env)
    return plan

# ========== Extract：依計畫抽欄位 ==========
def parse_jsonld_products(html, url):
    # 使用 extruct 抽 JSON-LD（盡量避免額外依賴在這個單檔；若要更完整，建議改成 extruct）
    try:
        import extruct
        from w3lib.html import get_base_url
        base = get_base_url(html, url)
        data = extruct.extract(html, base_url=base, syntaxes=["json-ld"])
        out = []
        for item in data.get("json-ld", []):
            node = item if isinstance(item, dict) else {}
            nodes = node.get("@graph") if "@graph" in node else [node]
            for n in nodes:
                typ = n.get("@type")
                if (isinstance(typ, list) and "Product" in typ) or typ == "Product":
                    out.append(n)
        return out
    except Exception:
        return []

def extract_field(strategy, soup, jsonld_list, derived):
    t = strategy.get("type")
    if t == "jsonld":
        path = strategy.get("path","")
        for jd in jsonld_list:
            cur = jd
            ok = True
            for k in path.split("."):
                if isinstance(cur, list): cur = cur[0] if cur else {}
                if not isinstance(cur, dict) or k not in cur:
                    ok = False; break
                cur = cur[k]
            if ok and cur: return cur if not isinstance(cur, dict) else json.dumps(cur, ensure_ascii=False)
        return None
    if t == "css_text":
        sel = strategy.get("selector")
        attr = strategy.get("attr")
        el = soup.select_one(sel) if sel else None
        if not el: return None
        return el.get(attr) if attr else el.get_text(" ", strip=True)
    if t == "constant":
        return strategy.get("value")
    if t == "regex_from":
        src = strategy.get("source"); pat = strategy.get("pattern")
        txt = str(derived.get(src,""))
        m = re.search(pat, txt, re.I)
        if not m: return None
        return " ".join([g for g in m.groups() if g is not None])
    return None

def to_ml(val):
    s = str(val).lower()
    m = re.search(r"(\d+(?:\.\d+)?)\s*(ml|l)\b", s)
    if not m: return None
    num = float(m.group(1))
    return int(num*1000) if m.group(2)=="l" else int(num)

def extract_record_by_plan(plan_site, html, url):
    soup = BeautifulSoup(html, "lxml")
    jsonld_list = parse_jsonld_products(html, url)
    rec = {"product_url": url}
    derived = {}
    for f in plan_site.get("fields", []):
        name = f["name"]
        val = None
        for strat in f.get("strategies", []):
            val = extract_field(strat, soup, jsonld_list, derived)
            if val: break
        # 簡單後處理
        for pp in f.get("postprocess", []) if f.get("postprocess") else []:
            if pp.get("type") == "strip" and val is not None:
                val = str(val).strip()
            if pp.get("type") == "to_ml" and val is not None:
                conv = to_ml(val)
                val = conv if conv is not None else val
        rec[name] = val
        derived[name] = val
    return rec

def crawl_with_plan(plan, max_pages_each=200, timeout=15):
    records = []
    with httpx.Client(follow_redirects=True, headers={"User-Agent": UA}) as client:
        for site in plan["sites"]:
            base = site["base"]
            crawl = site.get("crawl", {})
            allow = [p.lower() for p in crawl.get("allowed_path_patterns",["/product","/products"])]
            deny  = [p.lower() for p in crawl.get("deny_path_patterns",[])]
            queue = [base]
            seen = set()
            while queue and len(seen) < max_pages_each:
                u = queue.pop(0)
                if u in seen: continue
                seen.add(u)
                try:
                    r = client.get(u, timeout=timeout)
                    if r.status_code >= 400: continue
                    url_path = urlparse(u).path.lower()
                    if any(d in url_path for d in deny): 
                        continue
                    if any(a in url_path for a in allow):
                        rec = extract_record_by_plan(site, r.text, u)
                        # 加上通用欄位
                        rec.setdefault("brand", None)
                        rec.setdefault("product_name", None)
                        rec["last_seen_utc"] = ts_utc()
                        rec["source_site"] = urlparse(u).netloc
                        # 嘗試 size_ml 推斷
                        if rec.get("size_ml") is None:
                            candidate = rec.get("product_name") or ""
                            ml = to_ml(candidate)
                            if ml: rec["size_ml"] = ml
                        records.append(rec)
                    # 擴展鏈結
                    soup = BeautifulSoup(r.text, "lxml")
                    for a in soup.select("a[href]"):
                        href = urljoin(u, a.get("href"))
                        if same_site(href, base) and len(seen)+len(queue) < max_pages_each*3:
                            if not any(d in href.lower() for d in deny):
                                queue.append(href)
                    # 速率控制
                    time.sleep(random.uniform(0.3, 0.8))
                except Exception:
                    continue
    return records

# ========== 主流程 ==========
def main():
    ap = argparse.ArgumentParser(description="Planner→Scraper one-shot runner")
    ap.add_argument("--provider", choices=["openai","azure"], default="openai", help="LLM provider")
    ap.add_argument("--sites", nargs="+", required=True, help="Site list, e.g., https://www.kohcoconutworldwide.com ...")
    ap.add_argument("--brand-brief-file", required=True, help="Brand brief text/markdown file")
    ap.add_argument("--outdir", default="output", help="Output directory")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    brand_brief = open(args.brand_brief_file, "r", encoding="utf-8").read()

    print("[1/3] Generating extraction plan via LLM ...")
    plan = generate_plan(brand_brief, args.sites, provider=args.provider)
    plan_path = os.path.join(args.outdir, "extraction_plan.json")
    with open(plan_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    print(f"Saved plan → {plan_path}")

    print("[2/3] Crawling with plan ...")
    recs = crawl_with_plan(plan, max_pages_each=200)
    print(f"Collected records: {len(recs)}")

    print("[3/3] Exporting ...")
    df = pd.DataFrame(recs)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = os.path.join(args.outdir, f"products_{ts}.csv")
    pq_path  = os.path.join(args.outdir, f"products_{ts}.parquet")
    df.to_csv(csv_path, index=False)
    try:
        df.to_parquet(pq_path, index=False)
    except Exception:
        pass
    print(f"CSV → {csv_path}")
    print(f"Parquet → {pq_path} (if supported)")

if __name__ == "__main__":
    main()

    return record
