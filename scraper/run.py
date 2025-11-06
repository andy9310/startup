#!/usr/bin/env python3
import os, json, re, argparse, time, sys, io, random
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse
import httpx
import pandas as pd
from bs4 import BeautifulSoup
import os
from dotenv import load_dotenv
print("OPENAI_API_KEY currently loaded as:", os.getenv("OPENAI_API_KEY"))

# ========== 設定 ==========
UA = "BABI-MarketDev-Scraper/1.0 (+contact: your-email@example.com)"
load_dotenv()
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
def build_data_source_prompt(brand_brief):
    return f"""You are a market development strategist. Analyze the brand information and suggest useful data sources.
                BRAND_BRIEF:
                {brand_brief}

                Your task:
                1. Extract target countries/regions mentioned in the brief
                2. Identify key product categories and ingredients to research
                3. Suggest specific website types and sources that would help market development:
                - Competitor product sites (to analyze ingredients and positioning)
                - Distributor/wholesaler directories
                - Regulatory/compliance databases for target markets
                - Industry reports and market data

                Return ONLY valid JSON with this structure:
                {{
                "target_countries": ["United States", "Canada", ...],
                "product_categories": ["coconut water", "aloe vera beverages", ...],
                "key_ingredients_to_track": ["coconut water", "aloe vera", ...],
                "suggested_data_sources": [
                    {{"type": "competitor_products", "reason": "analyze ingredients", "examples": ["https://example.com"]}},
                    {{"type": "distributor_directory", "reason": "find partners", "examples": [...]}}
                ]
                }}
            """

def build_prompt(brand_brief, sites, probe, schema, data_source_analysis):
    return f"""You are a data extraction planner for market development.
Return ONLY valid JSON following the given SCHEMA.

BRAND_BRIEF:
{brand_brief}

TARGET_COUNTRIES:
{json.dumps(data_source_analysis.get('target_countries', []), indent=2)}

KEY_INGREDIENTS_TO_TRACK:
{json.dumps(data_source_analysis.get('key_ingredients_to_track', []), indent=2)}

SITES:
{json.dumps(sites, indent=2)}

PROBE_SUMMARY:
{json.dumps(probe, ensure_ascii=False, indent=2)[:12000]}

SCHEMA:
{schema}

IMPORTANT: Focus extraction on INGREDIENTS only. Prioritize finding ingredient lists and country availability.
"""

PLAN_SCHEMA = {
  "project":"string",
  "version":"string(ISO date)",
  "target_countries":["United States","Canada"],
  "sites":[
    {
      "base":"https://example.com",
      "site_type":"competitor_products | distributor_directory | regulatory_database",
      "crawl":{
        "allowed_path_patterns":["/products","/product","/ingredients","/where-to-buy","/contact","/distributors"],
        "deny_path_patterns":["/cart","/account","/privacy","/terms","/blog","/news"],
        "max_pages":50,"rate_limit_rps":1.5,"use_sitemap":False,
        "pagination_hints":["?page=","/page/"]
      },
      "fields":[
        {"name":"brand","priority":"must","strategies":[{"type":"jsonld","path":"brand.name"},{"type":"css_text","selector":".brand-name, h1"},{"type":"constant","value":"<Brand>"}]},
        {"name":"product_name","priority":"must","strategies":[{"type":"jsonld","path":"name"},{"type":"css_text","selector":"h1, .product-title, .product-name"}]},
        {"name":"ingredients","priority":"must","strategies":[{"type":"jsonld","path":"ingredients"},{"type":"css_text","selector":".ingredients, .ingredient-list, [class*='ingredient'], #ingredients"}]},
        {"name":"available_countries","priority":"optional","strategies":[{"type":"css_text","selector":".countries, .available-in, .distribution"}]},
        {"name":"distributor_name","priority":"optional","strategies":[{"type":"css_text","selector":".distributor, .partner-name"}]},
        {"name":"distributor_country","priority":"optional","strategies":[{"type":"css_text","selector":".country, .location"}]}
      ],
      "contacts":{"contact_email_selectors":["a[href^='mailto:']"],"contact_form_paths":["/contact","/wholesale","/distributors"]},
      "compliance":{"respect_robots":True,"delay_seconds_range":[0.5,1.2],"user_agent":"BABI-MarketDev-Scraper/1.0"}
    }
  ],
  "score_thresholds":{"field_coverage_min":0.4,"record_completeness_min":0.3}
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

def analyze_data_sources(brand_brief, provider="openai"):
    """Phase 1: LLM analyzes Brand.md to suggest useful data sources"""
    env = load_env()
    prompt = build_data_source_prompt(brand_brief)
    if provider == "azure":
        analysis = call_azure_openai_json(prompt, env)
    else:
        analysis = call_openai_json(prompt, env)
    return analysis

def generate_plan(brand_brief, sites, data_source_analysis, provider="openai"):
    """Phase 2: Generate extraction plan based on data source analysis"""
    env = load_env()
    probe = run_probe(sites, max_pages=5)  # Reduced to 5 pages for faster probing
    schema = json.dumps(PLAN_SCHEMA, ensure_ascii=False, indent=2)
    prompt = build_prompt(brand_brief, sites, probe, schema, data_source_analysis)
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

def crawl_with_plan(plan, max_pages_each=50, timeout=15):
    """Phase 3: Crawl with plan, focusing on ingredients and country filtering"""
    records = []
    target_countries = [c.lower() for c in plan.get("target_countries", [])]
    
    with httpx.Client(follow_redirects=True, headers={"User-Agent": UA}) as client:
        for site in plan["sites"]:
            base = site["base"]
            site_type = site.get("site_type", "unknown")
            crawl = site.get("crawl", {})
            allow = [p.lower() for p in crawl.get("allowed_path_patterns",["/product","/products","/ingredients"])]
            deny  = [p.lower() for p in crawl.get("deny_path_patterns",[])]
            queue = [base]
            seen = set()
            
            print(f"  Crawling {base} (type: {site_type}, max: {max_pages_each} pages)...")
            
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
                    
                    # Extract on relevant pages
                    if any(a in url_path for a in allow) or len(allow) == 0:
                        rec = extract_record_by_plan(site, r.text, u)
                        
                        # Add common fields
                        rec.setdefault("brand", None)
                        rec.setdefault("product_name", None)
                        rec.setdefault("ingredients", None)
                        rec["last_seen_utc"] = ts_utc()
                        rec["source_site"] = urlparse(u).netloc
                        rec["site_type"] = site_type
                        
                        # Country filtering: only include if relevant to target countries
                        include_record = False
                        if target_countries:
                            rec_text = str(rec).lower()
                            for country in target_countries:
                                if country in rec_text:
                                    include_record = True
                                    break
                        else:
                            include_record = True
                        
                        # Only add if has ingredients OR is a distributor record
                        if include_record and (rec.get("ingredients") or site_type == "distributor_directory"):
                            records.append(rec)
                            print(f"    ✓ Extracted: {rec.get('product_name') or rec.get('distributor_name', 'N/A')[:50]}")
                    
                    # Expand links (more selective to avoid irrelevant pages)
                    soup = BeautifulSoup(r.text, "lxml")
                    for a in soup.select("a[href]"):
                        href = urljoin(u, a.get("href"))
                        href_lower = href.lower()
                        if same_site(href, base) and len(seen)+len(queue) < max_pages_each*2:
                            # More selective link following
                            if any(keyword in href_lower for keyword in ["/product", "/ingredient", "/distributor", "/where", "/contact"]):
                                if not any(d in href_lower for d in deny):
                                    queue.append(href)
                    
                    # Rate control
                    time.sleep(random.uniform(0.5, 1.0))
                except Exception as e:
                    continue
            
            print(f"  Finished {base}: {len([r for r in records if r['source_site'] == urlparse(base).netloc])} records extracted")
    
    return records

# ========== 主流程 ==========
def main():
    ap = argparse.ArgumentParser(description="Ingredient-focused Market Development Scraper")
    ap.add_argument("--provider", choices=["openai","azure"], default="openai", help="LLM provider")
    ap.add_argument("--sites", nargs="+", help="Optional: Specific sites to scrape. If not provided, uses data_source_analysis.json")
    ap.add_argument("--brand-brief-file", required=True, help="Brand brief markdown file (e.g., Brand.md)")
    ap.add_argument("--outdir", default="output", help="Output directory")
    ap.add_argument("--regenerate-analysis", action="store_true", help="Force regenerate data_source_analysis.json (requires API call)")
    ap.add_argument("--max-sites", type=int, default=5, help="Maximum number of sites to scrape from analysis (default: 5)")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    brand_brief = open(args.brand_brief_file, "r", encoding="utf-8").read()

    print("="*60)
    print("MARKET DEVELOPMENT SCRAPER")
    print("="*60)

    analysis_path = os.path.join(args.outdir, "data_source_analysis.json")
    
    # Phase 1: Load or generate data source analysis
    if os.path.exists(analysis_path) and not args.regenerate_analysis:
        print(f"\n[Phase 1/4] Loading existing data_source_analysis.json...")
        with open(analysis_path, "r", encoding="utf-8") as f:
            data_source_analysis = json.load(f)
        print(f"  ✓ Loaded from {analysis_path}")
        print(f"  (Use --regenerate-analysis to create new analysis via LLM)")
    else:
        print("\n[Phase 1/4] Analyzing Brand.md for market development insights...")
        print("  (This requires OpenAI API call)")
        try:
            data_source_analysis = analyze_data_sources(brand_brief, provider=args.provider)
            with open(analysis_path, "w", encoding="utf-8") as f:
                json.dump(data_source_analysis, f, ensure_ascii=False, indent=2)
            print(f"  ✓ Saved analysis → {analysis_path}")
        except Exception as e:
            print(f"  ✗ API Error: {e}")
            print(f"\n  If you have quota issues, you can:")
            print(f"    1. Fix your OpenAI billing at https://platform.openai.com/account/billing")
            print(f"    2. Use existing analysis file if it exists")
            return
    
    print(f"\n Analysis Results:")
    print(f"  Target Countries: {', '.join(data_source_analysis.get('target_countries', []))}")
    print(f"  Product Categories: {', '.join(data_source_analysis.get('product_categories', []))}")
    print(f"  Key Ingredients to Track: {', '.join(data_source_analysis.get('key_ingredients_to_track', []))}")
    print(f"\n  Suggested Data Sources:")
    for ds in data_source_analysis.get('suggested_data_sources', []):
        print(f"    - {ds.get('type')}: {ds.get('reason')}")

    # Determine sites to scrape - PRIORITY: use sites from data_source_analysis.json
    if args.sites:
        sites = args.sites
        print(f"\n  Using user-provided sites: {sites}")
    else:
        # Extract ALL example URLs from data_source_analysis.json
        sites = []
        for ds in data_source_analysis.get('suggested_data_sources', []):
            examples = ds.get('examples', [])
            site_type = ds.get('type', 'unknown')
            print(f"\n  Extracting sites from '{site_type}':")
            for url in examples[:2]:  # Take up to 2 per category
                sites.append(url)
                print(f"    + {url}")
        
        # Limit total sites
        sites = sites[:args.max_sites]
        
        if not sites:
            print("\n  ⚠️  No sites found in data_source_analysis.json")
            print("     Please use --sites to provide URLs manually")
            return
        
        print(f"\n  → Total sites to scrape: {len(sites)} (limited to {args.max_sites})")

    # Phase 2: Generate extraction plan
    print(f"\n[Phase 2/4] Generating ingredient extraction plan via LLM...")
    print(f"  (This requires OpenAI API call)")
    try:
        plan = generate_plan(brand_brief, sites, data_source_analysis, provider=args.provider)
        plan["target_countries"] = data_source_analysis.get("target_countries", [])
        plan_path = os.path.join(args.outdir, "extraction_plan.json")
        with open(plan_path, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
        print(f"  ✓ Saved plan → {plan_path}")
    except Exception as e:
        print(f"  ✗ API Error: {e}")
        print(f"\n  Cannot proceed without extraction plan.")
        print(f"  Please resolve API quota issues: https://platform.openai.com/account/billing")
        return

    # Phase 3: Crawl with plan
    print(f"\n[Phase 3/4] Crawling websites (ingredient-focused)...")
    recs = crawl_with_plan(plan, max_pages_each=50)
    print(f"\n  ✓ Collected {len(recs)} records")

    # Phase 4: Export
    print(f"\n[Phase 4/4] Exporting results...")
    if len(recs) == 0:
        print("  ⚠️  No records extracted. Try different sites or adjust extraction strategies.")
        return
    
    df = pd.DataFrame(recs)
    
    # Reorder columns to prioritize ingredients
    priority_cols = ['brand', 'product_name', 'ingredients', 'available_countries', 
                     'distributor_name', 'distributor_country', 'source_site', 'site_type']
    other_cols = [c for c in df.columns if c not in priority_cols]
    df = df[[c for c in priority_cols if c in df.columns] + other_cols]
    
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = os.path.join(args.outdir, f"ingredients_{ts}.csv")
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"  CSV → {csv_path}")
    
    # Summary statistics
    print(f"\n📈 Summary:")
    print(f"  Total records: {len(df)}")
    if 'ingredients' in df.columns:
        with_ingredients = df['ingredients'].notna().sum()
        print(f"  Records with ingredients: {with_ingredients} ({with_ingredients/len(df)*100:.1f}%)")
    if 'site_type' in df.columns:
        print(f"  By source type:")
        for site_type, count in df['site_type'].value_counts().items():
            print(f"    - {site_type}: {count}")
    
    print(f"\n✅ Scraping complete! Check {args.outdir}/ for results.")

if __name__ == "__main__":
    main()
