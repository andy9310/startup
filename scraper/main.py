#!/usr/bin/env python3
"""
Babi Product Intelligence Scraper
Scrapes ingredient data from product websites and related policy/tariff data
"""

import os, json, re, argparse, time
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse
import httpx
import pandas as pd
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import OpenAI, AzureOpenAI

# Load environment variables
load_dotenv()

# Load prompts from JSON
def load_prompts():
    """Load all prompts from ai_extraction_prompts.json"""
    prompts_path = os.path.join(os.path.dirname(__file__), "ai_extraction_prompts.json")
    with open(prompts_path, "r", encoding="utf-8") as f:
        return json.load(f)

PROMPTS = load_prompts()
EXTRACT_PRODUCT_CONFIG_PROMPT = PROMPTS["EXTRACT_PRODUCT_CONFIG_PROMPT"]
EXTRACT_INGREDIENTS_PROMPT = PROMPTS["EXTRACT_INGREDIENTS_PROMPT"]
DETERMINE_HS_CODES_PROMPT = PROMPTS["DETERMINE_HS_CODES_PROMPT"]
EXTRACT_PRODUCTS_FROM_LISTING_PROMPT = PROMPTS["EXTRACT_PRODUCTS_FROM_LISTING_PROMPT"]
SEARCH_INDUSTRY_COMPANIES_PROMPT = PROMPTS["SEARCH_INDUSTRY_COMPANIES_PROMPT"]

# OpenAI configuration
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ========== Configuration ==========
# This will be populated by LLM from Brand.md
PRODUCT_CONFIG = {}
USER_AGENT = "BABI-Intelligence/1.0 (+contact@babi.com)"

# ========== LLM Functions ==========
def call_llm(prompt, provider="openai", model=None):
    """Call OpenAI or Azure OpenAI to get JSON response"""
    if not model:
        model = DEFAULT_MODEL
    
    try:
        if provider == "azure":
            client = AzureOpenAI(
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
            )
        else:
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0
        )
        
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"  ⚠️  LLM Error: {e}")
        return None

def extract_product_config_from_brand_md(brand_file_path, provider="openai"):
    """
    Use LLM to extract product configuration from Brand.md
    Returns structured product config with brands, websites, and target countries
    """
    print("\n[LLM] Analyzing Brand.md to extract product configuration...")
    
    # Read brand file
    try:
        with open(brand_file_path, "r", encoding="utf-8") as f:
            brand_content = f.read()
    except FileNotFoundError:
        print(f"  ⚠️  Brand file not found: {brand_file_path}")
        return None
    
    # Build LLM prompt using template from prompts.py
    prompt = EXTRACT_PRODUCT_CONFIG_PROMPT.format(brand_content=brand_content)
    
    result = call_llm(prompt, provider=provider)
    
    if result and "products" in result:
        products = result["products"]
        print(f"  ✓ Extracted {len(products)} product brands")
        for brand_name, config in products.items():
            print(f"    - {brand_name}: {len(config.get('websites', []))} website(s), {len(config.get('target_countries', []))} countries")
        return products
    else:
        print("  ⚠️  Failed to extract product config from LLM")
        return None

def extract_ingredients_with_llm(product_name, page_content, provider="openai"):
    """
    Use LLM to extract ingredients from product page content
    Fallback when HTML parsing fails
    """
    # Limit content to first 3000 chars to reduce cost
    page_content_trimmed = page_content[:3000]
    
    # Build prompt
    prompt = EXTRACT_INGREDIENTS_PROMPT.format(
        product_name=product_name,
        page_content=page_content_trimmed
    )
    
    result = call_llm(prompt, provider=provider)
    
    if result and result.get("ingredients"):
        confidence = result.get("confidence", "unknown")
        notes = result.get("notes", "")
        return {
            "ingredients": result["ingredients"],
            "extraction_method": "llm",
            "confidence": confidence,
            "notes": notes
        }
    
    return None

def determine_hs_codes_with_llm(products, provider="openai"):
    """
    Use LLM to determine appropriate HS codes based on product data
    Returns dict of HS codes grouped by category
    """
    print("\n[LLM] Determining HS codes based on products...")
    
    # Prepare simplified product data for LLM
    product_summaries = []
    for product in products:
        summary = {
            "name": product.get("product_name", "Unknown"),
            "ingredients": product.get("ingredients", "Not specified"),
            "brand": product.get("brand", "Unknown")
        }
        product_summaries.append(summary)
    
    # Build prompt
    prompt = DETERMINE_HS_CODES_PROMPT.format(
        products_json=json.dumps(product_summaries, indent=2, ensure_ascii=False)
    )
    
    result = call_llm(prompt, provider=provider)
    
    if result and "hs_codes" in result:
        hs_codes_data = result["hs_codes"]
        print(f"  ✓ Determined {len(hs_codes_data)} HS code categories")
        
        # Convert to simple dict format for tariff lookup
        hs_codes = {}
        for category_name, category_data in hs_codes_data.items():
            hs_code = category_data.get("hs_code")
            if hs_code:
                hs_codes[category_name] = hs_code
                print(f"    - {category_name}: {hs_code} ({len(category_data.get('products', []))} products)")
        
        return hs_codes
    else:
        print("  ⚠️  Failed to determine HS codes from LLM")
        return None

def search_industry_companies(brand_file_path, provider="openai"):
    """
    Use LLM to analyze Brand.md and generate a list of companies in the same industry/field
    Returns a comprehensive company list with names, types, websites, and product URLs
    """
    print("\n[LLM] Analyzing Brand.md to search industry companies...")
    
    # Read brand file
    try:
        with open(brand_file_path, "r", encoding="utf-8") as f:
            brand_content = f.read()
    except FileNotFoundError:
        print(f"  ⚠️  Brand file not found: {brand_file_path}")
        return None
    
    # Build LLM prompt using template from ai_extraction_prompts.py
    prompt = SEARCH_INDUSTRY_COMPANIES_PROMPT.format(brand_content=brand_content)
    
    result = call_llm(prompt, provider=provider)
    
    if result and "companies" in result:
        companies = result["companies"]
        industry = result.get("industry", "Unknown Industry")
        search_criteria = result.get("search_criteria", {})
        
        print(f"  ✓ Industry: {industry}")
        print(f"  ✓ Identified {len(companies)} companies in the field")
        
        if search_criteria:
            print(f"\n  Search Criteria:")
            if "product_categories" in search_criteria:
                print(f"    - Product Categories: {', '.join(search_criteria['product_categories'][:3])}")
            if "target_regions" in search_criteria:
                print(f"    - Target Regions: {', '.join(search_criteria['target_regions'][:3])}")
        
        # Display top companies
        print(f"\n  Top Companies (by relevance):")
        for company in sorted(companies, key=lambda x: x.get('relevance_score', 0), reverse=True)[:10]:
            print(f"    - {company.get('name')} ({company.get('company_type')}) - Score: {company.get('relevance_score')}/10")
            print(f"      Region: {company.get('region')} | Category: {company.get('product_category')}")
            print(f"      {company.get('website')}")
        
        return result
    else:
        print("  ⚠️  Failed to get company list from LLM")
        return None

# ========== Product Scraping ==========
# Global flag for LLM ingredient extraction (set by command line)
USE_LLM_INGREDIENTS = False

def scrape_product_page(url, timeout=15):
    """Scrape a single product page for ingredients and key info"""
    try:
        with httpx.Client(follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url, timeout=timeout)
            if response.status_code >= 400:
                return None
            
            soup = BeautifulSoup(response.text, "lxml")
            
            # Extract data
            record = {
                "url": url,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
            }
            
            # Product name - extract and filter out navigation text
            product_name = None
            h1 = soup.select_one("h1, .product-title, .product-name")
            if h1:
                name_text = h1.get_text(strip=True)
                # Filter out common navigation/header text that's not product names
                invalid_names = [
                    "YOUR CART", "CART", "HOME", "SHOP", "PRODUCTS", "MENU", 
                    "COLLECTIONS", "STORE", "ABOUT", "CONTACT", "ACCOUNT",
                    "SEARCH", "LOGIN", "SIGN IN", "CHECKOUT", "WISHLIST"
                ]
                if name_text.upper() not in invalid_names and len(name_text) > 2:
                    product_name = name_text
            record["product_name"] = product_name
            
            # Ingredients (try multiple methods)
            ingredients_text = None
            
            # Method 1: Look for dedicated ingredients section
            ingredients_elem = soup.select_one(
                ".ingredients, .ingredient-list, [class*='ingredient'], "
                "#ingredients, [id*='ingredient']"
            )
            if ingredients_elem:
                ingredients_text = ingredients_elem.get_text(" ", strip=True)
            
            # Method 2: Look for "One ingredient" pattern (KOH Coconut style)
            if not ingredients_text:
                for elem in soup.find_all(string=re.compile(r"one ingredient", re.I)):
                    # Get the next sibling paragraphs
                    parent = elem.parent
                    next_p = parent.find_next("p")
                    if next_p:
                        text = next_p.get_text(strip=True)
                        if "made from" in text.lower() or "100%" in text:
                            ingredients_text = text
                            break
            
            # Method 3: Look for "Ingredients:" label
            if not ingredients_text:
                for elem in soup.find_all(string=re.compile(r"ingredients?:", re.I)):
                    parent = elem.parent
                    # Try next sibling or parent text
                    next_elem = parent.find_next_sibling()
                    if next_elem:
                        ingredients_text = next_elem.get_text(" ", strip=True)
                    else:
                        ingredients_text = parent.get_text(" ", strip=True)
                    break
            
            # Method 4: Look for text patterns like "100% Pure", "made from", etc.
            if not ingredients_text:
                for p in soup.find_all("p"):
                    text = p.get_text(strip=True).lower()
                    if any(pattern in text for pattern in ["100% pure", "made from", "contains only"]):
                        ingredients_text = p.get_text(strip=True)
                        break
            
            # Method 5: LLM Fallback (if HTML parsing failed and LLM enabled)
            if USE_LLM_INGREDIENTS and not ingredients_text and record.get("product_name"):
                # Use LLM to extract ingredients from page content
                page_text = soup.get_text(separator=" ", strip=True)
                try:
                    llm_result = extract_ingredients_with_llm(
                        product_name=record["product_name"],
                        page_content=page_text
                    )
                    
                    if llm_result and llm_result.get("ingredients"):
                        ingredients_text = llm_result["ingredients"]
                        record["extraction_method"] = "llm"
                        record["llm_confidence"] = llm_result.get("confidence")
                        if llm_result.get("notes"):
                            record["extraction_notes"] = llm_result["notes"]
                except Exception as e:
                    print(f"    ⚠️  LLM extraction failed: {e}")
                    pass
            
            record["ingredients"] = ingredients_text
            
            # Product description
            desc = soup.select_one(".description, .product-description, [class*='desc']")
            record["description"] = desc.get_text(" ", strip=True)[:500] if desc else None
            
            # Size/volume
            size_text = str(record.get("product_name", "")) + " " + str(record.get("description", ""))
            ml_match = re.search(r"(\d+(?:\.\d+)?)\s*(ml|l|liter)", size_text, re.I)
            if ml_match:
                num = float(ml_match.group(1))
                unit = ml_match.group(2).lower()
                record["volume_ml"] = int(num * 1000) if unit in ["l", "liter"] else int(num)
            else:
                record["volume_ml"] = None
            
            # Try to extract JSON-LD product data
            try:
                import extruct
                from w3lib.html import get_base_url
                base = get_base_url(response.text, url)
                data = extruct.extract(response.text, base_url=base, syntaxes=["json-ld"])
                
                for item in data.get("json-ld", []):
                    nodes = item.get("@graph", [item]) if isinstance(item, dict) else []
                    for node in nodes:
                        if node.get("@type") == "Product":
                            if not record.get("product_name"):
                                record["product_name"] = node.get("name")
                            if not record.get("description"):
                                record["description"] = node.get("description", "")[:500]
                            if not record.get("ingredients") and "ingredients" in node:
                                record["ingredients"] = node.get("ingredients")
                            break
            except:
                pass
            
            return record
    except Exception as e:
        print(f"  Error scraping {url}: {e}")
        return None

def scrape_product_listing_page(url, brand_name, provider="openai"):
    """Extract multiple products from a single listing/catalog page using LLM"""
    try:
        with httpx.Client(follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url, timeout=15)
            if response.status_code >= 400:
                return []
            
            soup = BeautifulSoup(response.text, "lxml")
            
            # Get page text content (limit to avoid token costs)
            page_text = soup.get_text(separator="\n", strip=True)
            page_content_trimmed = page_text[:5000]  # First 5000 chars
            
            # Use LLM to extract products dynamically
            print(f"    [LLM] Extracting products from listing page...")
            prompt = EXTRACT_PRODUCTS_FROM_LISTING_PROMPT.format(
                brand_name=brand_name,
                page_url=url,
                page_content=page_content_trimmed
            )
            
            result = call_llm(prompt, provider=provider)
            
            if result and "products" in result:
                products = []
                for product_data in result["products"]:
                    product_name = product_data.get("name")
                    if not product_name:
                        continue
                    
                    # Parse volume
                    volume_ml = None
                    volume_str = product_data.get("volume")
                    if volume_str:
                        # Extract first volume mentioned
                        ml_match = re.search(r'(\d+(?:\.\d+)?)\s*[Ll]', volume_str)
                        if ml_match:
                            volume_ml = int(float(ml_match.group(1)) * 1000)
                        else:
                            ml_match = re.search(r'(\d+)\s*ml', volume_str, re.I)
                            if ml_match:
                                volume_ml = int(ml_match.group(1))
                    
                    # Build full product name with brand
                    full_name = f"{brand_name} - {product_name}"
                    
                    products.append({
                        "url": url,
                        "scraped_at": datetime.now(timezone.utc).isoformat(),
                        "product_name": full_name,
                        "ingredients": product_data.get("ingredients"),
                        "description": product_data.get("description"),
                        "volume_ml": volume_ml,
                        "brand": brand_name
                    })
                
                print(f"    [LLM] Extracted {len(products)} products")
                return products
            else:
                print(f"    [LLM] Failed to extract products")
                return []
            
    except Exception as e:
        print(f"  Error extracting from listing page: {e}")
        return []

def deep_probe_for_nutrition_info(url, brand_name):
    """Deep probe a page for nutritional and ingredient information"""
    try:
        with httpx.Client(follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url, timeout=15)
            if response.status_code >= 400:
                return None
            
            soup = BeautifulSoup(response.text, "lxml")
            page_text = soup.get_text(separator="\n", strip=True).lower()
            
            nutrition_data = {
                "source_url": url,
                "found_keywords": [],
                "pdf_links": [],
                "nutritional_info": None,
                "ingredients_info": None
            }
            
            # Keywords to look for
            keywords = [
                "nutrition", "nutritional", "ingredient", "ingredients",
                "calories", "protein", "carbohydrate", "fat", "vitamin",
                "tech info", "technical", "composition", "facts"
            ]
            
            # Check if page contains nutrition-related keywords
            for keyword in keywords:
                if keyword in page_text:
                    nutrition_data["found_keywords"].append(keyword)
            
            # Look for PDF links with nutrition/ingredient info
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                link_text = link.get_text(strip=True).lower()
                
                # Check if link text or URL contains nutrition keywords
                if any(kw in link_text or kw in href.lower() for kw in keywords):
                    full_url = urljoin(url, href)
                    nutrition_data["pdf_links"].append({
                        "url": full_url,
                        "text": link.get_text(strip=True),
                        "type": "pdf" if href.endswith('.pdf') else "link"
                    })
            
            # Extract any visible nutritional information from the page
            nutrition_tables = soup.find_all(['table', 'div'], class_=lambda x: x and any(k in str(x).lower() for k in ['nutrition', 'ingredient']))
            if nutrition_tables:
                nutrition_data["nutritional_info"] = "\n".join([t.get_text(separator=" ", strip=True) for t in nutrition_tables[:2]])
            
            # Look for ingredient lists
            for elem in soup.find_all(['p', 'div', 'span']):
                text = elem.get_text(strip=True)
                if any(kw in text.lower() for kw in ['ingredient:', 'ingredients:', 'contains:']):
                    if len(text) < 1000:  # Reasonable length
                        nutrition_data["ingredients_info"] = text
                        break
            
            return nutrition_data if (nutrition_data["found_keywords"] or nutrition_data["pdf_links"]) else None
    
    except Exception as e:
        return None

def crawl_product_site(base_url, brand_name, max_pages=30, debug=False, deep_probe=True):
    """Crawl a product website to find all product pages and nutritional info"""
    print(f"\n[{brand_name}] Crawling {base_url}...")
    if deep_probe:
        print(f"  🔍 Deep probing enabled: searching for nutritional & ingredient data")
    
    products = []
    queue = [base_url]
    seen = set()
    found_links = []  # Track all links found for debugging
    nutrition_info_cache = {}  # Store nutrition data found on pages
    raw_content = []  # Store raw HTML content for each crawled page
    
    with httpx.Client(follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
        while queue and len(seen) < max_pages:
            url = queue.pop(0)
            if url in seen:
                continue
            seen.add(url)
            
            if debug:
                print(f"  [DEBUG] Visiting: {url}")
            
            try:
                response = client.get(url, timeout=15)
                if response.status_code >= 400:
                    if debug:
                        print(f"  [DEBUG] Status {response.status_code} - skipping")
                    continue
                
                # Store raw content (simplified structure)
                raw_content.append({
                    "url": url,
                    "brand": brand_name,
                    "status_code": response.status_code,
                    "content_type": response.headers.get("content-type", "unknown"),
                    "html_content": response.text,
                    "scraped_at": datetime.now(timezone.utc).isoformat()
                })
                
                soup = BeautifulSoup(response.text, "lxml")
                url_path = urlparse(url).path.lower()
                
                # Deep probe this page for nutritional info
                if deep_probe:
                    nutrition_data = deep_probe_for_nutrition_info(url, brand_name)
                    if nutrition_data:
                        nutrition_info_cache[url] = nutrition_data
                        if nutrition_data["pdf_links"]:
                            print(f"  🔍 Found {len(nutrition_data['pdf_links'])} nutrition resource(s) on {urlparse(url).path}")
                            for pdf in nutrition_data["pdf_links"]:
                                print(f"     → {pdf['text']}: {pdf['url']}")
                
                # If this looks like a product page, extract it
                product_keywords = ["/product", "/shop", "/store", "/item", "/products", "/drinks", "/beverage", "/menu", 
                                   "/tea-", "/noyu", "/viva"]  # Brand-specific patterns
                if any(keyword in url_path for keyword in product_keywords):
                    if debug:
                        print(f"  [DEBUG] ✓ Matched product URL pattern: {url_path}")
                    
                    # Check if this is a product listing page (multiple products on one page)
                    if "/products" in url_path and brand_name in ["VIVALOE", "KOH Coconut", "NOYU Teas"]:
                        # Try to extract multiple products from listing page using LLM
                        listing_products = scrape_product_listing_page(url, brand_name, provider="openai")
                        if listing_products:
                            products.extend(listing_products)
                            for p in listing_products:
                                print(f"  ✓ {p['product_name']} (from listing)")
                            if debug:
                                print(f"  [DEBUG] Extracted {len(listing_products)} products from listing page")
                    else:
                        # Single product page
                        product = scrape_product_page(url)
                        if product and product.get("product_name"):
                            product["brand"] = brand_name
                            products.append(product)
                            print(f"  ✓ {product['product_name']}")
                
                # Find more product links
                base_domain = urlparse(base_url).netloc
                links_on_page = 0
                for a in soup.select("a[href]"):
                    href = urljoin(url, a.get("href"))
                    if urlparse(href).netloc == base_domain:
                        href_lower = href.lower()
                        found_links.append(href_lower)
                        links_on_page += 1
                        
                        # Follow product-related AND nutrition-related links
                        link_keywords = ["/product", "/shop", "/store", "/where", "/products", "/drinks", "/beverage", "/menu", "/our-",
                                       "/tea-", "/noyu", "/viva"]  # Product patterns
                        
                        # Deep probing: Also follow info/tech/nutrition pages
                        nutrition_keywords = ["faq", "tech", "info", "nutrition", "ingredient", "about", "specification"]
                        
                        should_follow = any(kw in href_lower for kw in link_keywords)
                        if deep_probe and not should_follow:
                            should_follow = any(kw in href_lower for kw in nutrition_keywords)
                        
                        if should_follow:
                            # Skip cart, account, etc.
                            if not any(skip in href_lower for skip in ["/cart", "/account", "/login", "/checkout"]):
                                if href not in seen and href not in queue:
                                    queue.append(href)
                                    if debug:
                                        print(f"  [DEBUG] → Queued: {href}")
                
                if debug:
                    print(f"  [DEBUG] Found {links_on_page} links on this page, {len(queue)} in queue")
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                if debug:
                    print(f"  [DEBUG] Error: {e}")
                continue
    
    print(f"  Found {len(products)} products")
    
    # Report nutrition data found
    if deep_probe and nutrition_info_cache:
        print(f"  🔍 Deep probe results: {len(nutrition_info_cache)} pages with nutrition/ingredient data")
    
    if debug and len(products) == 0:
        print(f"\n  [DEBUG] No products found. Sample of links discovered:")
        for link in found_links[:20]:
            print(f"    - {link}")
    
    return {
        "products": products,
        "nutrition_data": nutrition_info_cache,
        "raw_content": raw_content
    }

def scrape_all_products(product_config, debug=False, deep_probe=True):
    """Scrape all product websites using LLM-extracted config"""
    print("PHASE 1: SCRAPING PRODUCT WEBSITES")
    all_products = []
    all_nutrition_data = {}
    all_raw_content = []  # Collect all raw HTML content
    
    for brand_name, config in product_config.items():
        websites = config.get("websites", [])
        for website_url in websites:
            result = crawl_product_site(website_url, brand_name, max_pages=30, debug=debug, deep_probe=deep_probe)
            
            # Handle new dict return format
            products = result["products"] if isinstance(result, dict) else result
            nutrition_data = result.get("nutrition_data", {}) if isinstance(result, dict) else {}
            raw_content = result.get("raw_content", []) if isinstance(result, dict) else []
            
            # Add target countries to each product
            target_countries = config.get("target_countries", [])
            for product in products:
                product["target_countries"] = target_countries
            all_products.extend(products)
            
            # Store nutrition data by brand
            if nutrition_data:
                all_nutrition_data[f"{brand_name}_{website_url}"] = nutrition_data
            
            # Collect raw content
            if raw_content:
                all_raw_content.extend(raw_content)
    
    return {
        "products": all_products,
        "nutrition_data": all_nutrition_data,
        "raw_content": all_raw_content
    }

def load_company_list(outdir):
    """
    Load initial company list from JSON file
    Returns dict with companies list, or None if not found
    """
    company_list_file = os.path.join(outdir, "initial_company_list.json")
    
    if not os.path.exists(company_list_file):
        return None
    
    try:
        with open(company_list_file, "r", encoding="utf-8") as f:
            company_list = json.load(f)
        return company_list
    except Exception as e:
        print(f"  ⚠️  Error loading company list: {e}")
        return None

def scrape_company_list(company_list_data, debug=False, max_per_site=20):
    """
    Scrape products from companies in the initial company list
    
    Args:
        company_list_data: Dict with companies list
        debug: Enable debug output
        max_per_site: Max pages to scrape per site
    
    Returns:
        Dict with company_products, raw_content, and scraping_status
    """
    print("\n" + "="*60)
    print("PHASE 1B: SCRAPING INDUSTRY COMPANY WEBSITES")
    print("="*60)
    
    company_products = []
    market_raw_content = []  # Collect raw HTML from company scraping
    scraping_status = {}  # Track scraping success/failure per company
    
    # Get companies list
    companies = company_list_data.get("companies", [])
    if not companies:
        print("  ⚠️  No companies found in list")
        return {
            "company_products": [],
            "raw_content": []
        }
    
    print(f"\n[Industry Companies] Scraping {len(companies)} company websites...")
    
    # Sort by relevance score (highest first)
    companies_sorted = sorted(companies, key=lambda x: x.get('relevance_score', 0), reverse=True)
    
    # Scrape top companies (limit to 20 for efficiency)
    for company in companies_sorted[:20]:
        company_name = company.get("name", "Unknown")
        products_url = company.get("products_url", "")
        company_type = company.get("company_type", "")
        relevance_score = company.get("relevance_score", 0)
        product_category = company.get("product_category", "")
        region = company.get("region", "")
        
        if not products_url:
            print(f"  ⚠️  {company_name}: No products URL provided")
            continue
        
        print(f"\n  Scraping {company_name} ({company_type}, score: {relevance_score}/10)")
        print(f"    URL: {products_url}")
        print(f"    Category: {product_category} | Region: {region}")
        
        try:
            # Use existing crawl function
            result = crawl_product_site(
                products_url,
                brand_name=company_name,
                max_pages=max_per_site,
                debug=debug,
                deep_probe=False  # Faster scraping for market intel
            )
            
            products = result["products"] if isinstance(result, dict) else result
            raw_content = result.get("raw_content", []) if isinstance(result, dict) else []
            
            # Add company metadata to each product
            for product in products:
                product["company_name"] = company_name
                product["company_type"] = company_type
                product["product_category"] = product_category
                product["region"] = region
                product["relevance_score"] = relevance_score
                product["data_type"] = "industry_company_product"
            
            company_products.extend(products)
            if raw_content:
                market_raw_content.extend(raw_content)
            
            # Track scraping status
            if len(products) > 0:
                scraping_status[company_name] = {
                    "status": "success",
                    "products_found": len(products),
                    "url": products_url
                }
                print(f"    ✓ Scraped {len(products)} products")
            else:
                scraping_status[company_name] = {
                    "status": "no_products",
                    "products_found": 0,
                    "url": products_url,
                    "note": "Website scraped but no products extracted"
                }
                print(f"    ⚠️  No products found")
            
        except Exception as e:
            error_msg = str(e)
            # Determine error type
            if "404" in error_msg or "Not Found" in error_msg:
                error_type = "404_not_found"
            elif "timeout" in error_msg.lower():
                error_type = "timeout"
            elif "connection" in error_msg.lower():
                error_type = "connection_failed"
            else:
                error_type = "error"
            
            scraping_status[company_name] = {
                "status": error_type,
                "products_found": 0,
                "url": products_url,
                "error": error_msg
            }
            print(f"    ⚠️  Error scraping {company_name}: {e}")
            continue
    
    return {
        "company_products": company_products,
        "raw_content": market_raw_content,
        "scraping_status": scraping_status
    }

# ========== Policy Data Scraping ==========
def extract_ingredient_keywords(products):
    """
    Extract key ingredients from product data for policy searches
    Uses 3-tier fallback:
    1. Extract from ingredients field (if available)
    2. Analyze product names for keywords
    3. Use hardcoded keywords from Brand.md
    """
    keywords = set()
    
    # Tier 1: Try to extract from ingredients field
    for product in products:
        ingredients = product.get("ingredients", "")
        if ingredients:
            text = str(ingredients).lower()
            
            # Main ingredients
            if "coconut" in text:
                keywords.add("coconut water")
                keywords.add("coconut")
            if "aloe" in text:
                keywords.add("aloe vera")
                keywords.add("aloe")
            if "tea" in text:
                keywords.add("tea")
                keywords.add("beverage")
            
            # Additives/preservatives that might be regulated
            if "sugar" in text or "sweetener" in text:
                keywords.add("sweetener")
            if "preservative" in text or "sodium benzoate" in text:
                keywords.add("preservative")
            if "color" in text or "colour" in text:
                keywords.add("food coloring")
    
    # Tier 2: If no ingredients found, analyze product names
    if not keywords:
        print("  ⚠️  No ingredients found in HTML, analyzing product names...")
        
        for product in products:
            product_name = product.get("product_name", "").lower()
            brand = product.get("brand", "").lower()
            
            # KOH Coconut products
            if "coconut" in product_name or "koh" in brand:
                keywords.add("coconut water")
                keywords.add("coconut")
                keywords.add("beverage")
            
            # VIVALOE products
            if "aloe" in product_name or "vivaloe" in brand:
                keywords.add("aloe vera")
                keywords.add("aloe")
                keywords.add("beverage")
            
            # NOYU Teas products
            if "tea" in product_name or "noyu" in brand:
                keywords.add("tea")
                keywords.add("beverage")
            
            # Flavor-related (might have regulations)
            if any(flavor in product_name for flavor in ["mango", "watermelon", "lemon"]):
                keywords.add("natural flavoring")
    
    # Tier 3: If still no keywords, use hardcoded from Brand.md
    if not keywords:
        print("  ⚠️  No keywords from products, using Brand.md defaults...")
        keywords = {
            "coconut water",
            "aloe vera", 
            "tea",
            "beverage",
            "natural flavoring",
            "preservative"
        }
    
    print(f"  ✓ Generated {len(keywords)} keywords: {', '.join(sorted(keywords))}")
    return list(keywords)

def scrape_wto_eping(keywords, countries, max_results=50):
    """
    Scrape WTO ePing for SPS/TBT notifications
    Note: WTO ePing has an API - this is a simplified version
    """
    print("\n[WTO ePing] Searching SPS/TBT notifications...")
    
    # WTO ePing API endpoint (public)
    base_url = "https://epingalert.org/api/v1/search"
    
    notifications = []
    
    try:
        with httpx.Client(timeout=30) as client:
            for keyword in keywords[:5]:  # Limit API calls
                print(f"  Searching: {keyword}")
                
                params = {
                    "q": keyword,
                    "limit": max_results // len(keywords),
                    "sort": "date_desc"
                }
                
                try:
                    response = client.get(base_url, params=params)
                    if response.status_code == 200:
                        data = response.json()
                        results = data.get("results", [])
                        
                        for item in results:
                            # Filter by target countries
                            notifying_country = item.get("country", "")
                            if any(country.lower() in notifying_country.lower() for country in countries):
                                notifications.append({
                                    "source": "WTO ePing",
                                    "notification_id": item.get("id"),
                                    "title": item.get("title"),
                                    "country": notifying_country,
                                    "type": item.get("type"),  # SPS or TBT
                                    "date": item.get("date_published"),
                                    "keyword": keyword,
                                    "url": f"https://epingalert.org/notification/{item.get('id')}"
                                })
                        
                        print(f"    Found {len(results)} notifications")
                        time.sleep(1)  # Rate limiting
                except:
                    pass
    except Exception as e:
        print(f"  Warning: ePing API unavailable ({e})")
        print(f"  Note: Using demo data. For real data, register at https://epingalert.org/api")
        
        # Demo data
        for keyword in keywords[:3]:
            notifications.append({
                "source": "WTO ePing (DEMO)",
                "notification_id": f"DEMO-{len(notifications)+1}",
                "title": f"Sample notification regarding {keyword} regulations",
                "country": countries[0] if countries else "United States",
                "type": "SPS",
                "date": datetime.now().isoformat(),
                "keyword": keyword,
                "url": "https://epingalert.org"
            })
    
    return notifications

def check_wits_data_availability(country_code):
    """
    Check data availability for a country in WITS UNCTAD TRAINS
    Returns: dict with available years, partners, nomenclature, etc.
    API: https://wits.worldbank.org/API/V1/wits/datasource/trn/dataavailability/country/{code}/year/all
    """
    try:
        url = f"https://wits.worldbank.org/API/V1/wits/datasource/trn/dataavailability/country/{country_code}/year/all"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                # Extract available years (usually in format like [{"year": 2019, ...}, ...])
                available_years = []
                if isinstance(data, list):
                    for item in data:
                        year = item.get("year")
                        if year:
                            available_years.append(year)
                
                return {
                    "available": True,
                    "years": sorted(available_years, reverse=True),  # Most recent first
                    "data": data
                }
            else:
                return {"available": False, "years": [], "error": response.status_code}
    except Exception as e:
        return {"available": False, "years": [], "error": str(e)}

def scrape_wits_tariff(hs_code, country, year=2020):
    """
    Scrape tariff data from World Bank WITS API (UNCTAD TRAINS dataset)
    Documentation: https://wits.worldbank.org/witsapiintro.aspx
    Official endpoint: https://wits.worldbank.org/API/V1/SDMX/V21/datasource/TRN/...
    """
    try:
        # WITS UNCTAD TRAINS country numeric codes (not ISO3)
        # Reference: https://wits.worldbank.org/API/V1/wits/datasource/trn/dataavailability/country/
        country_codes = {
            "China": "156",          # CHN
            "United States": "840",  # USA (correct code)
            "Canada": "124",         # CAN
            "Ireland": "372",        # IRL
            "Taiwan": "158",         # TWN (Chinese Taipei)
            "Hong Kong": "344",      # HKG
            "Cambodia": "116",       # KHM
            "Guam": "316",          # GUM
            "Western United States": "840",  # Same as USA
            "Central Canada": "124",         # Same as CAN
            "United Kingdom": "826", # GBR
            "UK": "826",            # GBR
            "Germany": "276",       # DEU
            "France": "250"         # FRA
        }
        
        reporter_code = country_codes.get(country)
        if not reporter_code:
            return None
        
        # Step 1: Check data availability first
        availability = check_wits_data_availability(reporter_code)
        
        if not availability.get("available") or not availability.get("years"):
            # Log that no data is available for this country
            import os
            debug_file = "wits_api_debug.log"
            with open(debug_file, "a", encoding="utf-8") as f:
                f.write(f"\n[{datetime.now()}] WITS Data Not Available\n")
                f.write(f"  Country: {country} (code: {reporter_code})\n")
                f.write(f"  Error: {availability.get('error', 'No years available')}\n")
            return None
        
        # Use the most recent available year instead of the requested year
        available_years = availability["years"]
        actual_year = available_years[0] if available_years else year
        
        # Clean HS code (WITS expects 6-digit without dots)
        hs_code_clean = hs_code.replace(".", "")[:6]
        
        # WITS UNCTAD TRAINS API - SDMX V21 format
        # Format: /datasource/TRN/reporter/{code}/partner/{partner}/product/{hs6}/year/{year}/datatype/{type}?format=JSON
        # partner: 000 = World (MFN rates)
        # datatype: reported (original ad valorem) or aveestimated (AVE for specific duties)
        base_url = "https://wits.worldbank.org/API/V1/SDMX/V21/datasource/TRN"
        url = f"{base_url}/reporter/{reporter_code}/partner/000/product/{hs_code_clean}/year/{actual_year}/datatype/reported"
        
        params = {
            "format": "JSON"
        }
        
        with httpx.Client(timeout=30, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url, params=params)
            
            # Debug: Log response status
            if response.status_code != 200:
                # Store error info for debugging
                import os
                debug_file = "wits_api_debug.log"
                with open(debug_file, "a", encoding="utf-8") as f:
                    f.write(f"\n[{datetime.now()}] WITS API Error\n")
                    f.write(f"  URL: {url}?format=JSON\n")
                    f.write(f"  Country: {country} (code: {reporter_code})\n")
                    f.write(f"  HS Code: {hs_code_clean}\n")
                    f.write(f"  Year used: {actual_year}\n")
                    f.write(f"  Available years: {', '.join(map(str, available_years[:5]))}\n")
                    f.write(f"  Status: {response.status_code}\n")
                    f.write(f"  Response: {response.text[:500]}\n")
                return None
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # WITS SDMX JSON structure: {"Series": [{"Obs": [{"OBS_VALUE": ...}]}]}
                    # Each Series contains observations with tariff rates
                    series_list = data.get("Series", [])
                    
                    if series_list and len(series_list) > 0:
                        for series in series_list:
                            # Get tariff type from series attributes
                            tariff_type = series.get("TARIFFTYPE", "")
                            obs_list = series.get("Obs", [])
                            
                            if obs_list and len(obs_list) > 0:
                                # Get the observation (usually first one for single year query)
                                obs = obs_list[0]
                                obs_value = obs.get("OBS_VALUE")
                                
                                if obs_value is not None:
                                    # Found MFN rate
                                    if "MFN" in tariff_type.upper() or tariff_type == "":
                                        return {
                                            "rate": f"{float(obs_value):.2f}%",
                                            "type": "MFN" if "MFN" in tariff_type.upper() else "Applied",
                                            "source": "World Bank WITS (UNCTAD TRAINS)",
                                            "year": obs.get("Time", actual_year),
                                            "additional_info": f"Simple average at HS6 level, {series.get('TOTALNOOFLINES', 'N/A')} tariff lines"
                                        }
                        
                        # If no MFN found, return first available series
                        if series_list[0].get("Obs"):
                            first_obs = series_list[0]["Obs"][0]
                            obs_value = first_obs.get("OBS_VALUE")
                            if obs_value is not None:
                                return {
                                    "rate": f"{float(obs_value):.2f}%",
                                    "type": series_list[0].get("TARIFFTYPE", "Applied"),
                                    "source": "World Bank WITS (UNCTAD TRAINS)",
                                    "year": first_obs.get("Time", actual_year),
                                    "additional_info": "HS6 simple average"
                                }
                
                except Exception as parse_error:
                    # Log parsing error
                    import os
                    debug_file = "wits_api_debug.log"
                    with open(debug_file, "a", encoding="utf-8") as f:
                        f.write(f"\n[{datetime.now()}] WITS Parsing Error\n")
                        f.write(f"  Error: {str(parse_error)}\n")
                        f.write(f"  Response: {response.text[:1000]}\n")
        
        return None
        
    except Exception as e:
        return None

def scrape_uk_tariff(hs_code):
    """Scrape tariff from GOV.UK Trade Tariff API"""
    try:
        # GOV.UK Trade Tariff API - Public endpoint
        # https://www.trade-tariff.service.gov.uk/api/v2/commodities/{hs_code}
        hs_code_clean = hs_code.replace(".", "")
        url = f"https://www.trade-tariff.service.gov.uk/api/v2/commodities/{hs_code_clean}"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract MFN (Most Favored Nation) duty
                duties = data.get("data", {}).get("attributes", {}).get("import_measures", [])
                
                for measure in duties:
                    # Look for MFN tariff (third country duty)
                    measure_type = measure.get("measure_type", {}).get("description", "")
                    if "Third country" in measure_type or "MFN" in measure_type:
                        duty_expression = measure.get("duty_expression", {})
                        base = duty_expression.get("base", "")
                        formatted = duty_expression.get("formatted_base", "")
                        
                        if formatted:
                            return {
                                "rate": formatted,
                                "type": "MFN",
                                "source": "GOV.UK Trade Tariff",
                                "additional_info": measure_type
                            }
                
                # If no MFN found, get first available duty
                if duties:
                    first_duty = duties[0].get("duty_expression", {}).get("formatted_base", "")
                    if first_duty:
                        return {
                            "rate": first_duty,
                            "type": "Standard",
                            "source": "GOV.UK Trade Tariff",
                            "additional_info": "First available rate"
                        }
        
        return None
    except Exception as e:
        return None

def scrape_usa_tariff(hs_code):
    """Scrape tariff from USITC (US International Trade Commission)"""
    try:
        # USITC Harmonized Tariff Schedule API
        # https://hts.usitc.gov/api/search?query={hs_code}
        hs_code_clean = hs_code.replace(".", "")
        url = f"https://hts.usitc.gov/api/search"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url, params={"query": hs_code_clean})
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                
                for result in results:
                    # Check if HS code matches
                    if hs_code_clean in result.get("hts_no", ""):
                        rates = result.get("general_rate_of_duty", "")
                        if rates:
                            return {
                                "rate": rates,
                                "type": "General/MFN",
                                "source": "USITC HTS",
                                "additional_info": result.get("description", "")
                            }
        
        return None
    except Exception as e:
        return None

def scrape_eu_tariff(hs_code):
    """Scrape tariff from EU TARIC database"""
    try:
        # EU TARIC (Integrated Tariff of the European Communities)
        # Using Access2Markets API (EU's official trade portal)
        hs_code_clean = hs_code.replace(".", "")
        url = f"https://trade.ec.europa.eu/access-to-markets/api/tariffs"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url, params={
                "productCode": hs_code_clean,
                "market": "EU"
            })
            
            if response.status_code == 200:
                data = response.json()
                tariff = data.get("tariff", {})
                duty_rate = tariff.get("mfn_duty", "")
                
                if duty_rate:
                    return {
                        "rate": duty_rate,
                        "type": "MFN",
                        "source": "EU TARIC",
                        "additional_info": tariff.get("description", "")
                    }
        
        return None
    except Exception as e:
        return None

def scrape_canada_tariff(hs_code):
    """Scrape tariff from Canada Border Services Agency"""
    try:
        # Canadian Customs Tariff - Online search tool
        # https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/2024/01-99/tblmod-eng.html
        hs_code_clean = hs_code.replace(".", "")
        
        # CBSA uses chapter-based HTML pages
        chapter = hs_code_clean[:2]
        url = f"https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/2024/01-99/tblmod-{chapter}-eng.html"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "lxml")
                
                # Look for the HS code in tables
                for table in soup.find_all('table'):
                    for row in table.find_all('tr'):
                        cells = row.find_all(['td', 'th'])
                        
                        # Check if this row contains our HS code
                        for i, cell in enumerate(cells):
                            cell_text = cell.get_text(strip=True)
                            if hs_code_clean in cell_text.replace(".", ""):
                                # Look for MFN rate in adjacent cells
                                # CBSA format: [HS Code] [Description] [MFN] [Preferential]
                                if i + 2 < len(cells):
                                    mfn_rate = cells[i + 2].get_text(strip=True)
                                    if mfn_rate and mfn_rate != "MFN":
                                        return {
                                            "rate": mfn_rate,
                                            "type": "MFN",
                                            "source": "CBSA Canada",
                                            "additional_info": "Canadian Customs Tariff 2024"
                                        }
        
        return None
        
    except Exception as e:
        return None

def scrape_china_tariff(hs_code):
    """Scrape tariff from China Customs"""
    try:
        # China Integrated Tariff Query System
        # http://43.248.49.97/ (China Customs public database)
        # Alternative: Use ITC Trade Map data
        hs_code_clean = hs_code.replace(".", "")
        
        # Try China Customs English portal
        url = "http://english.customs.gov.cn/Statics/tariff.html"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            # Try to search for the HS code
            # Note: This may require POST request with form data
            response = client.get(url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "lxml")
                
                # Look for tariff data in the page
                # China's structure varies, so this is simplified
                for table in soup.find_all('table'):
                    for row in table.find_all('tr'):
                        row_text = row.get_text()
                        if hs_code_clean[:6] in row_text.replace(".", ""):
                            cells = row.find_all(['td', 'th'])
                            # Try to extract tariff rate
                            for cell in cells:
                                cell_text = cell.get_text(strip=True)
                                # Look for percentage pattern
                                if '%' in cell_text and any(c.isdigit() for c in cell_text):
                                    return {
                                        "rate": cell_text,
                                        "type": "MFN",
                                        "source": "China Customs",
                                        "additional_info": "Retrieved from China Customs portal"
                                    }
        
        # Fallback: Use known rates for beverage categories
        # Based on China's 2024 tariff schedule
        beverage_rates = {
            "2009": "15-30%",  # Fruit juices
            "2202": "15-20%",  # Waters and soft drinks
            "2106": "15-25%"   # Food preparations
        }
        
        chapter = hs_code_clean[:4]
        if chapter in beverage_rates:
            return {
                "rate": beverage_rates[chapter],
                "type": "MFN (Estimated)",
                "source": "China Customs Reference",
                "additional_info": f"Typical range for HS {chapter}. Verify at http://english.customs.gov.cn/"
            }
        
        return None
        
    except Exception as e:
        return None

def scrape_hongkong_tariff(hs_code):
    """Get Hong Kong tariff (Free port - no tariffs)"""
    # Hong Kong is a free port with no tariffs on most goods
    return {
        "rate": "0%",
        "type": "Free Port",
        "source": "Hong Kong Customs",
        "additional_info": "Hong Kong is a free port with no tariffs on most imported goods"
    }

def scrape_taiwan_tariff(hs_code):
    """Scrape tariff from Taiwan Customs"""
    try:
        # Taiwan Customs - Tariff Portal
        # https://portal.sw.nat.gov.tw/APGA/GA01
        hs_code_clean = hs_code.replace(".", "")
        
        # Taiwan uses CCC code (Chinese Commodity Classification)
        # which is based on HS code
        url = "https://portal.sw.nat.gov.tw/APGA/GA01E"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            # Taiwan portal may require form submission
            response = client.get(url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "lxml")
                
                # Look for tariff data
                for table in soup.find_all('table'):
                    for row in table.find_all('tr'):
                        row_text = row.get_text()
                        if hs_code_clean[:6] in row_text.replace(".", ""):
                            cells = row.find_all(['td', 'th'])
                            for cell in cells:
                                cell_text = cell.get_text(strip=True)
                                if '%' in cell_text and any(c.isdigit() for c in cell_text):
                                    return {
                                        "rate": cell_text,
                                        "type": "General",
                                        "source": "Taiwan Customs",
                                        "additional_info": "Taiwan CCC Tariff"
                                    }
        
        # Fallback: Use typical Taiwan rates for beverages
        beverage_rates = {
            "2009": "20-25%",  # Fruit juices
            "2202": "20%",     # Soft drinks
            "2106": "15-20%"   # Food preparations
        }
        
        chapter = hs_code_clean[:4]
        if chapter in beverage_rates:
            return {
                "rate": beverage_rates[chapter],
                "type": "General (Estimated)",
                "source": "Taiwan Customs Reference",
                "additional_info": f"Typical rate for HS {chapter}. Verify at https://portal.sw.nat.gov.tw/"
            }
        
        return None
        
    except Exception as e:
        return None

def scrape_cambodia_tariff(hs_code):
    """Scrape tariff from Cambodia Customs / ASEAN"""
    try:
        # Cambodia uses ASEAN Harmonized Tariff Nomenclature (AHTN)
        # ASEAN Trade Repository: https://atr.asean.org/
        hs_code_clean = hs_code.replace(".", "")
        
        url = "https://atr.asean.org/tariff"
        
        with httpx.Client(timeout=15, headers={"User-Agent": USER_AGENT}) as client:
            response = client.get(url, params={
                "hs_code": hs_code_clean,
                "country": "KH"  # Cambodia ISO code
            })
            
            if response.status_code == 200:
                data = response.json() if 'json' in response.headers.get('content-type', '') else None
                
                if data and isinstance(data, dict):
                    tariff_rate = data.get("mfn_rate") or data.get("applied_rate")
                    if tariff_rate:
                        return {
                            "rate": str(tariff_rate) + "%",
                            "type": "MFN",
                            "source": "ASEAN Trade Repository",
                            "additional_info": "Cambodia AHTN Tariff"
                        }
        
        # Cambodia has relatively low tariffs under ATIGA
        # Most processed foods: 7-15%
        beverage_rates = {
            "2009": "7-15%",   # Fruit juices
            "2202": "7-15%",   # Soft drinks
            "2106": "7-15%"    # Food preparations
        }
        
        chapter = hs_code_clean[:4]
        if chapter in beverage_rates:
            return {
                "rate": beverage_rates[chapter],
                "type": "MFN (Estimated)",
                "source": "Cambodia Customs Reference",
                "additional_info": f"Typical rate for HS {chapter}. Verify at https://atr.asean.org/"
            }
        
        return None
        
    except Exception as e:
        return None

def scrape_country_tariff(hs_code, country, use_wits=True, debug=False):
    """
    Route to appropriate tariff scraper with WITS fallback
    Strategy: Try WITS API first, then fall back to country-specific APIs
    """
    
    if debug:
        print(f"      [DEBUG] Starting tariff lookup for {country} - HS {hs_code}")
    
    # Step 1: Try WITS API first (since you registered)
    if use_wits:
        if debug:
            # Show which endpoint will be tried (numeric codes)
            country_codes = {
                "China": "156", "United States": "840", "Canada": "124",
                "Ireland": "372", "Taiwan": "158", "Hong Kong": "344",
                "Cambodia": "116", "Guam": "316",
                "Western United States": "840", "Central Canada": "124"
            }
            reporter_code = country_codes.get(country, "???")
            hs_clean = hs_code.replace(".", "")[:6]
            print(f"      [DEBUG] → Trying WITS API: reporter={reporter_code}, product={hs_clean}")
        
        wits_data = scrape_wits_tariff(hs_code, country, year=2020)
        
        if wits_data:
            if debug:
                print(f"      [DEBUG] ✓ WITS API succeeded: {wits_data['rate']}")
            return wits_data
        else:
            if debug:
                print(f"      [DEBUG] ✗ WITS API failed (check wits_api_debug.log for details)")
    
    # Step 2: Fall back to country-specific scrapers
    country_lower = country.lower()
    
    # Hong Kong is always free port
    if "hong kong" in country_lower:
        if debug:
            print(f"      [DEBUG] → Using Hong Kong Free Port (0%)")
        return scrape_hongkong_tariff(hs_code)
    
    # Route to country-specific scrapers
    if "ireland" in country_lower or "uk" in country_lower or "united kingdom" in country_lower:
        if debug:
            print(f"      [DEBUG] → Trying GOV.UK Trade Tariff API...")
        result = scrape_uk_tariff(hs_code)
        if debug:
            print(f"      [DEBUG] {'✓' if result else '✗'} GOV.UK API {'succeeded' if result else 'failed'}")
        return result
    
    elif "united states" in country_lower or "usa" in country_lower or "guam" in country_lower:
        if debug:
            print(f"      [DEBUG] → Trying USITC HTS API...")
        result = scrape_usa_tariff(hs_code)
        if debug:
            print(f"      [DEBUG] {'✓' if result else '✗'} USITC API {'succeeded' if result else 'failed'}")
        return result
    
    elif "canada" in country_lower:
        if debug:
            print(f"      [DEBUG] → Trying CBSA Canada web scraping...")
        result = scrape_canada_tariff(hs_code)
        if debug:
            print(f"      [DEBUG] {'✓' if result else '✗'} CBSA scraping {'succeeded' if result else 'failed'}")
        return result
    
    elif "china" in country_lower:
        if debug:
            print(f"      [DEBUG] → Trying China Customs + reference rates...")
        result = scrape_china_tariff(hs_code)
        if debug:
            print(f"      [DEBUG] {'✓' if result else '✗'} China source {'succeeded' if result else 'failed'}")
        return result
    
    elif "taiwan" in country_lower:
        if debug:
            print(f"      [DEBUG] → Trying Taiwan Customs + reference rates...")
        result = scrape_taiwan_tariff(hs_code)
        if debug:
            print(f"      [DEBUG] {'✓' if result else '✗'} Taiwan source {'succeeded' if result else 'failed'}")
        return result
    
    elif "cambodia" in country_lower:
        if debug:
            print(f"      [DEBUG] → Trying ASEAN Trade Repository + reference rates...")
        result = scrape_cambodia_tariff(hs_code)
        if debug:
            print(f"      [DEBUG] {'✓' if result else '✗'} Cambodia source {'succeeded' if result else 'failed'}")
        return result
    
    else:
        if debug:
            print(f"      [DEBUG] ✗ No API available for {country}")
        return None

def scrape_tariff_data(hs_codes, countries, debug=False):
    """
    Scrape tariff data using WITS API + country-specific APIs
    Strategy: Try WITS first (since registered), then fall back to country APIs
    """
    print(f"\n[Tariff Data] Searching tariffs via WITS API + country-specific sources...")
    if debug:
        print(f"  [DEBUG] Tariff scraping debug mode enabled")
    tariffs = []
    
    for product_type, hs_code in hs_codes.items():
        print(f"  HS Code {hs_code} ({product_type})")
        
        for country in countries:
            # Use country-specific API with debug logging
            tariff_data = scrape_country_tariff(hs_code, country, use_wits=True, debug=debug)
            
            if tariff_data:
                tariffs.append({
                    "source": tariff_data["source"],
                    "hs_code": hs_code,
                    "product_type": product_type,
                    "country": country,
                    "tariff_rate": tariff_data["rate"],
                    "tariff_type": tariff_data["type"],
                    "effective_date": datetime.now(timezone.utc).isoformat(),
                    "notes": tariff_data.get("additional_info", f"Retrieved from {tariff_data['source']}")
                })
                print(f"    ✓ {country}: {tariff_data['rate']} ({tariff_data['source']})")
            else:
                # Mark as manual lookup needed
                manual_urls = {
                    "Canada": "https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/menu-eng.html",
                    "Central Canada": "https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/menu-eng.html",
                    "China": "http://english.customs.gov.cn/",
                    "Taiwan": "https://portal.sw.nat.gov.tw/APGA/GA01",
                    "Cambodia": "https://www.asean.org/our-communities/economic-community/resilient-and-inclusive-asean/customs/"
                }
                
                manual_url = manual_urls.get(country, "https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm")
                
                tariffs.append({
                    "source": "Manual Lookup Required",
                    "hs_code": hs_code,
                    "product_type": product_type,
                    "country": country,
                    "tariff_rate": "N/A",
                    "tariff_type": "N/A",
                    "effective_date": datetime.now(timezone.utc).isoformat(),
                    "notes": f"API not available. Check manually at: {manual_url}"
                })
                print(f"    ⚠️  {country}: Manual lookup required")
        
        time.sleep(0.5)  # Rate limiting
    
    # Count how many we successfully retrieved
    successful = sum(1 for t in tariffs if t["source"] not in ["Not Available", "Manual Lookup Required"])
    wits_count = sum(1 for t in tariffs if "WITS" in t["source"])
    country_api_count = successful - wits_count
    total = len(tariffs)
    
    print(f"\n  ✓ Retrieved {successful}/{total} tariff rates")
    print(f"    • WITS API: {wits_count} tariffs")
    print(f"    • Country APIs: {country_api_count} tariffs")
    
    if successful < total:
        print(f"  ℹ️  {total - successful} tariffs require manual lookup (see CSV for URLs)")
    
    # Show debug log location if WITS failed
    if wits_count == 0 and debug:
        import os
        debug_file = "wits_api_debug.log"
        if os.path.exists(debug_file):
            print(f"\n  📋 WITS API debug log: {os.path.abspath(debug_file)}")
            print(f"     Check this file for detailed error messages")
    
    return tariffs

def scrape_policy_data(products, product_config, provider="openai", debug=False):
    """Scrape policy and tariff data based on product ingredients"""
    print("\n" + "="*60)
    print("PHASE 2: SCRAPING POLICY & TARIFF DATA")
    print("="*60)
    
    # Extract all unique target countries from product config
    all_target_countries = set()
    for config in product_config.values():
        all_target_countries.update(config.get("target_countries", []))
    all_target_countries = list(all_target_countries)
    
    print(f"\nTarget markets: {', '.join(all_target_countries)}")
    
    # Extract ingredient keywords
    keywords = extract_ingredient_keywords(products)
    print(f"Key ingredients to track: {', '.join(keywords)}")
    
    # Scrape WTO ePing
    notifications = scrape_wto_eping(keywords, all_target_countries)
    
    # Determine HS codes using LLM based on actual products
    hs_codes = determine_hs_codes_with_llm(products, provider=provider)
    
    if not hs_codes:
        print("  ⚠️  Using fallback HS codes")
        # Fallback HS codes
        hs_codes = {
            "coconut_water": "2009.89",
            "aloe_vera_beverages": "2202.99",
            "tea_beverages": "2202.10"
        }
    
    # Scrape tariff data with debug mode
    tariffs = scrape_tariff_data(hs_codes, all_target_countries, debug=debug)
    
    return {
        "notifications": notifications,
        "tariffs": tariffs,
        "keywords": keywords,
        "target_countries": all_target_countries,
        "hs_codes": hs_codes
    }

def extract_company_locations(company_name, website_url, raw_content_list, provider="openai"):
    """
    Extract company headquarters and branches from website content using LLM
    
    Args:
        company_name: Name of the company
        website_url: Company's website URL
        raw_content_list: List of raw HTML content from crawled pages
        provider: LLM provider ("openai")
    
    Returns:
        Dict with headquarters and branches information
    """
    # Find relevant pages for this company from raw content
    company_pages = [
        page for page in raw_content_list 
        if page.get("brand") == company_name or website_url in page.get("url", "")
    ]
    
    if not company_pages:
        # No raw content available, return default
        return {
            "headquarters": None,
            "branches": [],
            "extraction_confidence": "none",
            "notes": "No website content available for extraction"
        }
    
    # Prioritize pages that likely contain location info
    location_keywords = ["about", "contact", "location", "office", "company", "headquarters"]
    priority_pages = [
        page for page in company_pages
        if any(keyword in page.get("url", "").lower() for keyword in location_keywords)
    ]
    
    # Use priority pages if available, otherwise use first few pages
    pages_to_analyze = priority_pages[:3] if priority_pages else company_pages[:3]
    
    # Combine HTML content (limit to avoid token limits)
    combined_content = ""
    for page in pages_to_analyze:
        html = page.get("html_content", "")
        # Convert HTML to text (simple approach - extract text between tags)
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml")
        text = soup.get_text(separator="\n", strip=True)
        combined_content += f"\n\n=== PAGE: {page.get('url')} ===\n{text[:2000]}"  # Limit per page
    
    # Truncate if too long
    if len(combined_content) > 10000:
        combined_content = combined_content[:10000] + "\n\n[Content truncated...]"
    
    # Format prompt
    prompt = PROMPTS["EXTRACT_COMPANY_LOCATIONS_PROMPT"].format(
        company_name=company_name,
        website_content=combined_content
    )
    
    try:
        # Call LLM
        result = call_llm(prompt, provider=provider, response_format="json_object")
        
        if result and isinstance(result, dict):
            return result
        else:
            return {
                "headquarters": None,
                "branches": [],
                "extraction_confidence": "failed",
                "notes": "LLM extraction failed"
            }
    except Exception as e:
        print(f"  ⚠️  Error extracting locations for {company_name}: {e}")
        return {
            "headquarters": None,
            "branches": [],
            "extraction_confidence": "error",
            "notes": f"Error: {str(e)}"
        }

# ========== Final Output Generation ==========

def generate_company_portfolio_description(company, products_for_company):
    """Generate a product portfolio summary for a company using its scraped products.

    This uses the GENERATE_COMPANY_PORTFOLIO_PROMPT to turn raw product data into
    a concise 2-4 sentence portfolio overview with a balanced analytical + light
    marketing tone.
    """
    company_name = company.get("name")

    # If no products, do not call LLM
    if not products_for_company:
        return None

    # Build a compact product list for the prompt
    compact_products = []
    for p in products_for_company:
        compact_products.append({
            "product_name": p.get("product_name"),
            "description": p.get("description"),
            "ingredients": p.get("ingredients"),
            "category": p.get("product_category"),
            "region": p.get("region")
        })

    try:
        from .ai_extraction_prompts import PROMPTS  # not used anymore
    except Exception:
        pass

    try:
        # Load prompt template from JSON prompts file
        prompts_path = os.path.join(os.path.dirname(__file__), "ai_extraction_prompts.json")
        with open(prompts_path, "r", encoding="utf-8") as f:
            prompts_data = json.load(f)
        template = prompts_data.get("GENERATE_COMPANY_PORTFOLIO_PROMPT")
        if not template:
            return None

        products_json = json.dumps(compact_products, ensure_ascii=False, indent=2)
        prompt = template.format(
            company_name=company_name,
            products_json=products_json
        )

        result = call_llm(prompt, provider="openai")
        if result and isinstance(result, dict):
            summary = result.get("portfolio_summary")
            return summary
    except Exception as e:
        print(f"  ⚠️  Error generating portfolio summary for {company_name}: {e}")
        return None


def generate_company_profiles(company_list_data, company_products, own_products, raw_content_list=None, scraping_status=None):
    """
    Generate company_profiles.json with enriched company data
    Structure: Multiple related tables
    
    Args:
        company_list_data: Initial company list with metadata
        company_products: List of scraped company products
        own_products: List of own brand products
        raw_content_list: Raw HTML content from scraping
        scraping_status: Dict mapping company names to scraping status (success/error/404)
    """
    print("\n[Generating] Company Profiles...")
    
    if scraping_status is None:
        scraping_status = {}
    
    if not company_list_data:
        return None
    
    companies = company_list_data.get("companies", [])

    # Build index of products by company name for portfolio generation
    products_by_company = {}
    if company_products:
        for p in company_products:
            cname = p.get("company_name")
            if not cname:
                continue
            products_by_company.setdefault(cname, []).append(p)
    
    # Table 1: company_basic_info (with scraping status and portfolio summary)
    company_basic_info = []
    for company in companies:
        company_name = company.get("name")
        status_info = scraping_status.get(company_name, {})

        # Generate portfolio-based description if we have product data
        portfolio_summary = None
        products_for_company = products_by_company.get(company_name, [])
        if products_for_company:
            portfolio_summary = generate_company_portfolio_description(company, products_for_company)
        
        company_info = {
            "company_id": f"COMP_{companies.index(company) + 1:03d}",
            "name": company_name,
            "company_type": company.get("company_type"),
            "website": company.get("website"),
            "region": company.get("region"),
            "industry": company_list_data.get("industry"),
            "relevance_score": company.get("relevance_score"),
            # Prefer portfolio summary; fall back to original description
            "description": portfolio_summary or company.get("description"),
            "scraping_status": status_info.get("status", "not_scraped"),
            "products_scraped": status_info.get("products_found", 0)
        }
        
        # Add error details if scraping failed
        if status_info.get("status") in ["404_not_found", "timeout", "connection_failed", "error"]:
            company_info["scraping_error"] = status_info.get("error", "Unknown error")
        
        if status_info.get("note"):
            company_info["scraping_note"] = status_info.get("note")
        
        company_basic_info.append(company_info)
    
    # Table 2: company_fields (product categories)
    company_fields = []
    for company in companies:
        company_id = f"COMP_{companies.index(company) + 1:03d}"
        company_fields.append({
            "company_id": company_id,
            "company_name": company.get("name"),
            "primary_field": company.get("product_category"),
            "sub_fields": [company_list_data.get("industry")],
            "expertise_areas": company_list_data.get("search_criteria", {}).get("product_categories", [])
        })
    
    # Extract company locations using LLM (for both HQ and branches)
    print(f"\n[Extracting] Company locations using LLM...")
    company_locations = {}  # Cache extraction results
    
    if raw_content_list:
        for company in companies:
            company_name = company.get("name")
            website = company.get("website")
            print(f"  Extracting HQ/branches for {company_name}...")
            
            location_data = extract_company_locations(
                company_name=company_name,
                website_url=website,
                raw_content_list=raw_content_list,
                provider="openai"
            )
            company_locations[company_name] = location_data
    
    # Table 3: company_hq (headquarters) - Enhanced with LLM extraction
    company_hq = []
    
    for company in companies:
        company_id = f"COMP_{companies.index(company) + 1:03d}"
        company_name = company.get("name")
        website = company.get("website")
        
        # Use cached location data if available
        if company_name in company_locations:
            location_data = company_locations[company_name]
            hq_data = location_data.get("headquarters")
            
            if hq_data:
                company_hq.append({
                    "company_id": company_id,
                    "company_name": company_name,
                    "hq_city": hq_data.get("city"),
                    "hq_country": hq_data.get("country"),
                    "hq_region": hq_data.get("region"),
                    "hq_address": hq_data.get("address"),
                    "website": website,
                    "extraction_confidence": location_data.get("extraction_confidence")
                })
            else:
                # Fallback to basic region data
                company_hq.append({
                    "company_id": company_id,
                    "company_name": company_name,
                    "hq_city": None,
                    "hq_country": company.get("region", "").split(",")[0].strip() if "," in company.get("region", "") else company.get("region"),
                    "hq_region": company.get("region"),
                    "hq_address": None,
                    "website": website,
                    "extraction_confidence": location_data.get("extraction_confidence", "none")
                })
        else:
            # No extraction data, use basic data
            company_hq.append({
                "company_id": company_id,
                "company_name": company_name,
                "hq_city": None,
                "hq_country": company.get("region", "").split(",")[0].strip() if "," in company.get("region", "") else company.get("region"),
                "hq_region": company.get("region"),
                "hq_address": None,
                "website": website,
                "extraction_confidence": "none"
            })
    
    # Table 4: company_products (scraped products)
    company_products_table = []
    if company_products:
        for product in company_products:
            # Find matching company ID
            company_name = product.get("company_name")
            company_id = None
            for company in companies:
                if company.get("name") == company_name:
                    company_id = f"COMP_{companies.index(company) + 1:03d}"
                    break
            
            company_products_table.append({
                "company_id": company_id,
                "company_name": company_name,
                "product_name": product.get("product_name"),
                "product_url": product.get("url"),
                "price": product.get("price"),
                "ingredients": product.get("ingredients"),
                "description": product.get("description"),
                "scraped_at": product.get("scraped_at")
            })
    
    # Table 5: company_branches - Enhanced with LLM extraction
    company_branches = []
    
    for company in companies:
        company_id = f"COMP_{companies.index(company) + 1:03d}"
        company_name = company.get("name")
        
        # Use cached location data if available
        if company_name in company_locations:
            location_data = company_locations[company_name]
            branches = location_data.get("branches", [])
            
            for branch in branches:
                company_branches.append({
                    "company_id": company_id,
                    "company_name": company_name,
                    "location_type": branch.get("location_type"),
                    "branch_city": branch.get("city"),
                    "branch_country": branch.get("country"),
                    "branch_region": branch.get("region"),
                    "branch_address": branch.get("address"),
                    "description": branch.get("description"),
                    "extraction_confidence": location_data.get("extraction_confidence")
                })
    
    profiles = {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "industry": company_list_data.get("industry"),
            "total_companies": len(companies),
            "total_products_scraped": len(company_products) if company_products else 0
        },
        "tables": {
            "company_basic_info": company_basic_info,
            "company_fields": company_fields,
            "company_hq": company_hq,
            "company_products": company_products_table,
            "company_branches": company_branches
        }
    }
    
    print(f"  ✓ Generated {len(company_basic_info)} company profiles")
    print(f"  ✓ Created {len(profiles['tables'])} related tables")
    
    return profiles

def generate_trade_policy_report(policy_data, product_config):
    """
    Generate trade_policy_report.json with country vs country structure
    Structure: from_country -> to_country -> policies
    """
    print("\n[Generating] Trade Policy Report...")
    
    if not policy_data:
        return None
    
    # Extract target countries from product config
    all_countries = set()
    for brand_name, config in product_config.items():
        all_countries.update(config.get("target_countries", []))
    
    # Create country-to-country mapping
    trade_policies = []
    
    # For each notification, map from_country to to_country
    for notif in policy_data.get("notifications", []):
        countries = notif.get("countries", [])
        keyword = notif.get("keyword", "")
        
        for target_country in all_countries:
            # Check if this notification applies to target country
            if target_country in countries or not countries:
                trade_policies.append({
                    "from_country": "Exporting Country",  # User's origin
                    "to_country": target_country,
                    "policy_type": "Non-Tariff Barrier",
                    "regulation_title": notif.get("title"),
                    "regulation_code": notif.get("document_symbol"),
                    "product_keyword": keyword,
                    "issue_date": notif.get("issue_date"),
                    "description": notif.get("title"),
                    "countries_affected": countries,
                    "source_url": f"https://epingalert.org/en/Search/Index?viewData={notif.get('document_symbol', '')}"
                })
    
    # Group by country pairs
    country_pairs = {}
    for policy in trade_policies:
        pair_key = f"{policy['from_country']}→{policy['to_country']}"
        if pair_key not in country_pairs:
            country_pairs[pair_key] = {
                "from_country": policy['from_country'],
                "to_country": policy['to_country'],
                "policies": []
            }
        country_pairs[pair_key]["policies"].append({
            "policy_type": policy["policy_type"],
            "regulation_title": policy["regulation_title"],
            "regulation_code": policy["regulation_code"],
            "product_keyword": policy["product_keyword"],
            "issue_date": policy["issue_date"],
            "source_url": policy["source_url"]
        })
    
    report = {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_policies": len(trade_policies),
            "target_countries": list(all_countries),
            "country_pairs": len(country_pairs)
        },
        "trade_routes": list(country_pairs.values()),
        "summary_by_country": {}
    }
    
    # Add summary by destination country
    for country in all_countries:
        policies_for_country = [p for p in trade_policies if p["to_country"] == country]
        report["summary_by_country"][country] = {
            "total_policies": len(policies_for_country),
            "policy_types": list(set(p["policy_type"] for p in policies_for_country))
        }
    
    print(f"  ✓ Generated {len(country_pairs)} trade routes")
    print(f"  ✓ Total policies: {len(trade_policies)}")
    
    return report

def generate_product_tariff_report(policy_data, products, product_config):
    """
    Generate product_tariff_report.json with item-level tariffs
    Structure: product -> target_country -> tariff details
    """
    print("\n[Generating] Product Tariff Report...")
    
    if not policy_data:
        return None
    
    tariffs = policy_data.get("tariffs", [])
    hs_codes = policy_data.get("hs_codes", {})
    
    # Group products by category
    product_categories = {}
    for product in products:
        brand = product.get("brand", "Unknown")
        if brand not in product_categories:
            product_categories[brand] = []
        product_categories[brand].append(product)
    
    # Create product-level tariff entries
    product_tariffs = []
    
    for tariff in tariffs:
        hs_code = tariff.get("hs_code")
        country = tariff.get("country")
        
        # Find matching category for this HS code
        category_name = None
        for cat, code in hs_codes.items():
            if code == hs_code:
                category_name = cat
                break
        
        # Find products in this category
        matching_products = []
        for brand, prods in product_categories.items():
            for prod in prods:
                # Match by brand or category
                if category_name and category_name.lower() in prod.get("product_name", "").lower():
                    matching_products.append(prod)
        
        # Create tariff entry for each matching product
        for product in matching_products:
            product_tariffs.append({
                "product_name": product.get("product_name"),
                "brand": product.get("brand"),
                "product_category": category_name,
                "hs_code": hs_code,
                "target_country": country,
                "tariff_rate": tariff.get("rate"),
                "tariff_description": tariff.get("description"),
                "product_description": product.get("description"),
                "ingredients": product.get("ingredients"),
                "origin_country": "Exporting Country",
                "estimated_duty": "To be calculated",
                "additional_taxes": [],
                "total_cost_impact": "To be calculated"
            })
    
    # If no specific matches, create generic entries by HS code
    if not product_tariffs:
        for tariff in tariffs:
            hs_code = tariff.get("hs_code")
            country = tariff.get("country")
            category_name = None
            for cat, code in hs_codes.items():
                if code == hs_code:
                    category_name = cat
                    break
            
            product_tariffs.append({
                "product_name": f"{category_name} (Generic)",
                "brand": "All Brands",
                "product_category": category_name,
                "hs_code": hs_code,
                "target_country": country,
                "tariff_rate": tariff.get("rate"),
                "tariff_description": tariff.get("description"),
                "origin_country": "Exporting Country",
                "estimated_duty": "To be calculated",
                "additional_taxes": [],
                "total_cost_impact": "To be calculated"
            })
    
    # Group by product and country
    product_country_tariffs = {}
    for tariff_entry in product_tariffs:
        key = f"{tariff_entry['product_name']}_{tariff_entry['target_country']}"
        if key not in product_country_tariffs:
            product_country_tariffs[key] = tariff_entry
    
    report = {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_products": len(products),
            "total_tariff_entries": len(product_country_tariffs),
            "hs_codes_covered": list(hs_codes.values())
        },
        "product_tariffs": list(product_country_tariffs.values()),
        "summary_by_country": {},
        "summary_by_hs_code": {}
    }
    
    # Add summaries
    for tariff in product_tariffs:
        country = tariff["target_country"]
        if country not in report["summary_by_country"]:
            report["summary_by_country"][country] = {
                "total_products": 0,
                "average_tariff": "To be calculated",
                "products": []
            }
        report["summary_by_country"][country]["total_products"] += 1
        report["summary_by_country"][country]["products"].append(tariff["product_name"])
    
    for hs_code, category in hs_codes.items():
        code = hs_codes[hs_code]
        matching_tariffs = [t for t in product_tariffs if t["hs_code"] == code]
        report["summary_by_hs_code"][code] = {
            "category": hs_code,
            "total_countries": len(set(t["target_country"] for t in matching_tariffs)),
            "applicable_products": len(set(t["product_name"] for t in matching_tariffs))
        }
    
    print(f"  ✓ Generated {len(product_country_tariffs)} product-tariff entries")
    print(f"  ✓ Covering {len(report['summary_by_country'])} countries")
    
    return report

# ========== Main Workflow ==========
def main():
    global USE_LLM_INGREDIENTS
    
    parser = argparse.ArgumentParser(description="Babi Product Intelligence Scraper")
    parser.add_argument("--brand-file", required=True, help="Path to Brand.md file")
    parser.add_argument("--outdir", default="output", help="Output directory")
    parser.add_argument("--use-llm-ingredients", action="store_true", 
                       help="Use LLM to extract ingredients when HTML parsing fails (costs $)")
    parser.add_argument("--debug", action="store_true",
                       help="Enable debug mode to see detailed crawling information")
    args = parser.parse_args()
    
    # Set global flag for LLM ingredient extraction
    USE_LLM_INGREDIENTS = args.use_llm_ingredients
    
    os.makedirs(args.outdir, exist_ok=True)
    print("INTELLIGENCE SCRAPER")
    
    if USE_LLM_INGREDIENTS:
        print("🤖 LLM ingredient extraction: ENABLED")
    
    # Step 0: Extract product configuration from Brand.md using LLM
    product_config = None
    config_file = os.path.join(args.outdir, "product_config.json")
    
    if os.path.exists(config_file):
        print(f"\n[Config] Loading cached configuration from {config_file}")
        with open(config_file, "r", encoding="utf-8") as f:
            product_config = json.load(f)
    else:
        product_config = extract_product_config_from_brand_md(args.brand_file, provider="openai")
        if product_config:
            # Save config for reuse
            with open(config_file, "w", encoding="utf-8") as f:
                json.dump(product_config, f, ensure_ascii=False, indent=2)
            print(f"  ✓ Saved configuration → {config_file}")
    
    # Display configuration
    print(f"\n📋 Product Configuration:")
    for brand_name, config in product_config.items():
        print(f"  • {brand_name}")
        print(f"    Websites: {', '.join(config.get('websites', []))}")
        print(f"    Markets: {', '.join(config.get('target_countries', [])[:3])}{'...' if len(config.get('target_countries', [])) > 3 else ''}")
    
    # Phase 1: Scrape products
    print("PHASE 1: SCRAPING PRODUCT WEBSITES")
    scraping_result = scrape_all_products(product_config, debug=args.debug, deep_probe=True)
    
    # Handle dict or list return (for backwards compatibility)
    if isinstance(scraping_result, dict):
        products = scraping_result["products"]
        nutrition_data = scraping_result["nutrition_data"]
        raw_content = scraping_result.get("raw_content", [])
    else:
        products = scraping_result
        nutrition_data = {}
        raw_content = []
    
    # Save products
    products_file = os.path.join(args.outdir, "products.json")
    with open(products_file, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Saved {len(products)} products → {products_file}")
    
    # Save intermediate AI extraction data (structured LLM output)
    ai_extraction_file = os.path.join(args.outdir, "ai_extracted_structured_data.json")
    ai_extraction_data = {
        "extraction_timestamp": datetime.now(timezone.utc).isoformat(),
        "extraction_source": "LLM-based product extraction from website crawl",
        "total_products_extracted": len(products),
        "total_nutrition_records": len(nutrition_data) if nutrition_data else 0,
        "products": products,
        "nutrition_data": nutrition_data if nutrition_data else {}
    }
    with open(ai_extraction_file, "w", encoding="utf-8") as f:
        json.dump(ai_extraction_data, f, ensure_ascii=False, indent=2)
    print(f"✓ Saved AI extraction data → {ai_extraction_file}")
    
    # Save nutrition data separately
    if nutrition_data:
        nutrition_file = os.path.join(args.outdir, "nutrition_data.json")
        with open(nutrition_file, "w", encoding="utf-8") as f:
            json.dump(nutrition_data, f, ensure_ascii=False, indent=2)
        print(f"✓ Saved nutrition data → {nutrition_file}")
    
    # Save raw crawled content (will be combined with company raw content later)
    all_raw_content = raw_content.copy() if raw_content else []
    
    # Export to CSV
    if products:
        df = pd.DataFrame(products)
        csv_path = os.path.join(args.outdir, "products.csv")
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"✓ Exported to CSV → {csv_path}")
    
    # Phase 3: Industry Company Search (MOVED HERE - must run before Phase 1B)
    print("\n" + "="*60)
    print("PHASE 3: INDUSTRY COMPANY SEARCH")
    print("="*60)
    
    company_list_file = os.path.join(args.outdir, "initial_company_list.json")
    
    # Check if company list already exists
    if os.path.exists(company_list_file):
        print(f"\n[Company Search] Loading cached company list from {company_list_file}")
        with open(company_list_file, "r", encoding="utf-8") as f:
            company_list = json.load(f)
    else:
        # Generate new company list using LLM
        company_list = search_industry_companies(args.brand_file, provider="openai")
        
        if company_list:
            # Save company list
            with open(company_list_file, "w", encoding="utf-8") as f:
                json.dump(company_list, f, ensure_ascii=False, indent=2)
            print(f"\n✓ Saved initial company list → {company_list_file}")
            
            # Export companies to CSV
            if company_list.get("companies"):
                companies_df = pd.DataFrame(company_list["companies"])
                companies_csv = os.path.join(args.outdir, "initial_company_list.csv")
                companies_df.to_csv(companies_csv, index=False, encoding="utf-8-sig")
                print(f"✓ Exported company list → {companies_csv}")
                
                # Show statistics
                company_types = companies_df["company_type"].value_counts()
                print(f"\n  Company Types:")
                for ctype, count in company_types.items():
                    print(f"    - {ctype}: {count}")
        else:
            print("  ⚠️  Failed to generate company list")
            company_list = None
    
    # Phase 1B: Scrape company list
    company_products = []
    company_raw_content = []
    company_scraping_status = {}
    
    # Load company list (now guaranteed to exist if generated successfully)
    company_list_data = company_list if company_list else load_company_list(args.outdir)
    
    if company_list_data:
        # Scrape company websites
        scrape_result = scrape_company_list(
            company_list_data,
            debug=args.debug,
            max_per_site=20
        )
        
        company_products = scrape_result["company_products"]
        company_raw_content = scrape_result.get("raw_content", [])
        company_scraping_status = scrape_result.get("scraping_status", {})
        
        # Save company products
        if company_products:
            company_file = os.path.join(args.outdir, "company_products.json")
            with open(company_file, "w", encoding="utf-8") as f:
                json.dump(company_products, f, ensure_ascii=False, indent=2)
            print(f"\n✓ Saved {len(company_products)} company products → {company_file}")
            
            # Save intermediate AI extraction data for company products
            company_ai_extraction_file = os.path.join(args.outdir, "company_ai_extracted_structured_data.json")
            company_ai_extraction_data = {
                "extraction_timestamp": datetime.now(timezone.utc).isoformat(),
                "extraction_source": "LLM-based product extraction from company websites",
                "total_companies_scraped": len(set([p.get("company_name") for p in company_products if p.get("company_name")])),
                "total_products_extracted": len(company_products),
                "company_products": company_products
            }
            with open(company_ai_extraction_file, "w", encoding="utf-8") as f:
                json.dump(company_ai_extraction_data, f, ensure_ascii=False, indent=2)
            print(f"✓ Saved company AI extraction data → {company_ai_extraction_file}")
            
            # Export to CSV
            df_company = pd.DataFrame(company_products)
            company_csv = os.path.join(args.outdir, "company_products.csv")
            df_company.to_csv(company_csv, index=False, encoding="utf-8-sig")
            print(f"✓ Exported company products → {company_csv}")
            
            # Show statistics by company type
            if "company_type" in df_company.columns:
                type_counts = df_company["company_type"].value_counts()
                print(f"\n  Products by Company Type:")
                for ctype, count in type_counts.items():
                    print(f"    - {ctype}: {count} products")
        
        # Combine company raw content with own products raw content
        if company_raw_content:
            all_raw_content.extend(company_raw_content)
            print(f"✓ Added {len(company_raw_content)} company pages to raw content")
    else:
        print("\n⚠️  No initial_company_list.json found in output directory.")
        print("   Run Phase 3 first to generate company list.")
    
    # Phase 2: Scrape policy data
    policy_data = scrape_policy_data(products, product_config, provider="openai", debug=args.debug)
    
    # Save policy data
    policy_file = os.path.join(args.outdir, "policy_data.json")
    with open(policy_file, "w", encoding="utf-8") as f:
        json.dump(policy_data, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Saved policy data → {policy_file}")
    
    # Export notifications to CSV
    if policy_data["notifications"]:
        df_notif = pd.DataFrame(policy_data["notifications"])
        notif_csv = os.path.join(args.outdir, "policy_notifications.csv")
        df_notif.to_csv(notif_csv, index=False, encoding="utf-8-sig")
        print(f"✓ Exported notifications → {notif_csv}")
    
    # Export tariffs to CSV
    if policy_data["tariffs"]:
        df_tariff = pd.DataFrame(policy_data["tariffs"])
        tariff_csv = os.path.join(args.outdir, "tariffs.csv")
        df_tariff.to_csv(tariff_csv, index=False, encoding="utf-8-sig")
        print(f"✓ Exported tariffs → {tariff_csv}")
    
    # Save combined raw crawled content (Phase 1 + Phase 1B)
    if all_raw_content:
        raw_content_file = os.path.join(args.outdir, "crawled_site_content_raw.json")
        with open(raw_content_file, "w", encoding="utf-8") as f:
            json.dump(all_raw_content, f, ensure_ascii=False, indent=2)
        
        # Calculate total size
        total_size = sum(len(item["html_content"]) for item in all_raw_content)
        own_pages = len([x for x in all_raw_content if x.get("brand") in ["KOH Coconut", "VIVALOE", "NOYU Teas"]])
        company_pages = len(all_raw_content) - own_pages
        
        print(f"\n✓ Saved combined raw content → {raw_content_file}")
        print(f"  📊 Total: {len(all_raw_content)} pages ({total_size:,} characters, {total_size/1024/1024:.2f} MB)")
        print(f"     - Own brands: {own_pages} pages")
        print(f"     - Company products: {company_pages} pages")
    
    # ========== FINAL OUTPUT GENERATION ==========
    print("\n" + "="*60)
    print("GENERATING FINAL OUTPUT FILES")
    print("="*60)
    
    # 1. Generate company_profiles.json
    company_profiles = generate_company_profiles(
        company_list, 
        company_products, 
        products, 
        raw_content_list=all_raw_content,
        scraping_status=company_scraping_status
    )
    if company_profiles:
        profiles_file = os.path.join(args.outdir, "company_profiles.json")
        with open(profiles_file, "w", encoding="utf-8") as f:
            json.dump(company_profiles, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Saved company profiles → {profiles_file}")
        print(f"  📊 Tables: {', '.join(company_profiles['tables'].keys())}")
    
    # 2. Generate trade_policy_report.json
    trade_policy_report = generate_trade_policy_report(policy_data, product_config)
    if trade_policy_report:
        trade_file = os.path.join(args.outdir, "trade_policy_report.json")
        with open(trade_file, "w", encoding="utf-8") as f:
            json.dump(trade_policy_report, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Saved trade policy report → {trade_file}")
        print(f"  📊 Trade routes: {trade_policy_report['metadata']['country_pairs']}")
        print(f"  📊 Total policies: {trade_policy_report['metadata']['total_policies']}")
    
    # 3. Generate product_tariff_report.json
    product_tariff_report = generate_product_tariff_report(policy_data, products, product_config)
    if product_tariff_report:
        tariff_file = os.path.join(args.outdir, "product_tariff_report.json")
        with open(tariff_file, "w", encoding="utf-8") as f:
            json.dump(product_tariff_report, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Saved product tariff report → {tariff_file}")
        print(f"  📊 Tariff entries: {product_tariff_report['metadata']['total_tariff_entries']}")
        print(f"  📊 Countries covered: {len(product_tariff_report['summary_by_country'])}")
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Brands configured: {len(product_config)}")
    print(f"Products scraped: {len(products)}")
    
    # Ingredient extraction stats
    products_with_ingredients = sum(1 for p in products if p.get("ingredients"))
    llm_extracted = sum(1 for p in products if p.get("extraction_method") == "llm")
    html_extracted = products_with_ingredients - llm_extracted
    
    # HS codes summary
    if policy_data.get('hs_codes'):
        print(f"\nHS Codes Determined:")
        for category, code in policy_data['hs_codes'].items():
            print(f"  • {category}: {code}")
    
    # Company list summary
    if company_list:
        print(f"\nIndustry Company Search:")
        print(f"  ✓ Companies identified: {len(company_list.get('companies', []))}")
        print(f"  ✓ Industry: {company_list.get('industry', 'N/A')}")
        if company_list.get('search_criteria'):
            criteria = company_list['search_criteria']
            if criteria.get('target_regions'):
                print(f"  ✓ Target regions: {', '.join(criteria.get('target_regions', [])[:5])}")
    
    # Company scraping summary
    if company_products:
        print(f"\nIndustry Company Products Scraped:")
        print(f"  ✓ Total products: {len(company_products)}")
        if company_products and "company_type" in company_products[0]:
            type_counts = {}
            for p in company_products:
                ctype = p.get("company_type", "Unknown")
                type_counts[ctype] = type_counts.get(ctype, 0) + 1
            print(f"  ✓ By type: {', '.join([f'{k}={v}' for k,v in list(type_counts.items())[:3]])}")
    
    print(f"\nAll files saved to: {args.outdir}/")
    print("\n✅ Scraping complete!")

if __name__ == "__main__":
    main()
