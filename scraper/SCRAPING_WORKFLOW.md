# Complete Scraping Workflow Guide

This guide shows you the complete end-to-end workflow for using the BABI Intelligence Scraper.

## Overview

The scraper runs **automatically in a single command** with 3 integrated pipelines:

1. **Pipeline 1: Your Product Intelligence** - Your products + policy & tariff data
2. **Pipeline 2: Market Intelligence** - Industry company discovery + product scraping
3. **Final Output Generation** - Structured deliverables for database

## Quick Start - Full Process in One Command

### Step 1: Setup

1. Ensure you have `Brand.md` with your brand information
2. Set up your OpenAI API key in `.env`:
   ```
   OPENAI_API_KEY=sk-...
   ```

### Step 2: Run Complete Scraper

**Single command to run everything:**

```bash
python scraper\main.py --brand-file Brand.md
```

That's it! ✅ Everything runs automatically.

### What Happens Automatically

#### Phase 1: Your Product Scraping
```
1. Extract config from Brand.md
2. Scrape your product websites (KOH Coconut, VIVALOE)
3. Extract ingredients, descriptions, volumes
4. Scrape policy & tariff data for target markets
```

**Output files:**
- ✅ `products.json` / `products.csv` - Your products
- ✅ `ai_extracted_structured_data.json` - Extraction checkpoint
- ✅ `nutrition_data.json` - Nutrition facts
- ✅ `crawled_site_content_raw.json` - Raw HTML archive
- ✅ `policy_data.json` - Import regulations
- ✅ `tariffs.csv` / `policy_notifications.csv` - Trade data

#### Phase 2: Industry Company Search
```
4. LLM analyzes Brand.md to find industry companies
5. Generate comprehensive company list (20-30 companies)
6. Include manufacturers, brands, distributors, retailers
```

**Output files:**
- ✅ `initial_company_list.json` / `.csv` - Discovered companies

#### Phase 3: Company Website Scraping
```
7. Load company list from Phase 2
8. Scrape each company's product pages
9. Extract product details with LLM
10. Preserve company metadata (type, region, relevance)
```

**Output files:**
- ✅ `company_products.json` / `.csv` - All company products
- ✅ `company_ai_extracted_structured_data.json` - Extraction checkpoint
- ✅ `company_products_raw_content.json` - Raw HTML archive

#### Phase 4: Final Deliverables
```
11. Aggregate data into structured reports
12. Generate 3 main database-ready files
```

**Output files:**
- ✅ `company_profiles.json` - Company intelligence
- ✅ `trade_policy_report.json` - Policy analysis
- ✅ `product_tariff_report.json` - Tariff analysis

---

## Understanding the Output

### 1. Review Industry Companies

Open `initial_company_list.csv`:

| name | company_type | region | website | products_url | relevance_score |
|------|--------------|--------|---------|--------------|-----------------|
| Vita Coco | brand | Global | https://www.vitacoco.com | .../products | 10 |
| UNFI | distributor | United States | https://www.unfi.com | .../products | 9 |
| Whole Foods | retailer | United States | https://www.wholefoodsmarket.com | .../shop | 8 |

**Key fields:**
- `company_type`: brand, distributor, retailer, manufacturer, wholesaler
- `relevance_score`: 1-10 (how similar to your market space)
- `products_url`: URL scraped for products

### 2. Review Company Products

Open `company_products.csv`:

| product_name | company_name | company_type | price | ingredients | relevance_score |
|-------------|--------------|--------------|-------|-------------|-----------------|
| Vita Coco Pure | Vita Coco | brand | $12.99 | 100% Coconut Water | 10 |
| Organic Coconut Water | UNFI | distributor | - | - | 9 |

**Use this to:**
- Compare competitor products to yours
- See distributor portfolios (what they already carry)
- Identify market gaps
- Analyze pricing strategies

### 3. Review Final Deliverables

#### `company_profiles.json`
Structured company intelligence:
```json
{
  "companies": [
    {
      "name": "Vita Coco",
      "type": "brand",
      "region": "Global",
      "website": "https://www.vitacoco.com",
      "relevance_score": 10,
      "products_count": 25,
      "products": [...]
    }
  ]
}
```

#### `trade_policy_report.json`
Policy analysis by country:
```json
{
  "United States": {
    "notifications": [...],
    "regulations": [...]
  }
}
```

#### `product_tariff_report.json`
Tariff analysis by product:
```json
{
  "KOH Coconut Water": {
    "hs_code": "2009.81",
    "tariffs": {
      "United States": "0%",
      "Canada": "0%"
    }
  }
}
```

## Command Reference

### Full Process (Recommended)

```bash
python scraper\main.py --brand-file Brand.md
```

Runs everything: your products, policy data, industry companies, company scraping, and final reports.

### Optional Flags

#### Debug Mode

```bash
python scraper\main.py --brand-file Brand.md --debug
```

Shows detailed crawling information for troubleshooting.

#### Use LLM for Ingredient Extraction

```bash
python scraper\main.py --brand-file Brand.md --use-llm-ingredients
```

Uses AI to extract ingredients when HTML parsing fails (costs extra $.

#### Custom Output Directory

```bash
python scraper\main.py --brand-file Brand.md --outdir custom_output
```

Saves results to a different folder.

### Standalone: Industry Company Search Only

```bash
python scraper\market_recommendations.py --brand-file Brand.md
```

Generates just the `initial_company_list.json` without scraping.

## File Structure

After complete run, you'll have these files:

```
output/
├── Pipeline 1: Your Products
│   ├── products.json                          # YOUR products (final)
│   ├── products.csv                           # Spreadsheet format
│   ├── ai_extracted_structured_data.json      # Extraction checkpoint
│   ├── nutrition_data.json                    # Nutrition facts
│   └── crawled_site_content_raw.json         # Raw HTML archive
│
├── Pipeline 1: Policy & Tariffs
│   ├── policy_data.json                       # Import regulations
│   ├── tariffs.csv                            # Tariff data
│   └── policy_notifications.csv               # SPS/TBT notifications
│
├── Pipeline 2: Industry Companies
│   ├── initial_company_list.json              # Company discovery
│   ├── initial_company_list.csv               # Spreadsheet format
│   ├── company_products.json                  # All company products
│   ├── company_products.csv                   # Spreadsheet format
│   ├── company_ai_extracted_structured_data.json  # Extraction checkpoint
│   └── company_products_raw_content.json      # Raw HTML archive
│
└── Final Deliverables (Database-Ready)
    ├── company_profiles.json                  # Company intelligence
    ├── trade_policy_report.json               # Policy analysis
    └── product_tariff_report.json             # Tariff analysis
```

## Data Fields

### Your Products (`products.json`)
- `product_name` - Product name/flavor
- `ingredients` - Ingredient list
- `brand` - Your brand name (KOH Coconut, VIVALOE)
- `url` - Source URL
- `target_countries` - from Brand.md
- `volume` - Size/volume info

### Company Products (`company_products.json`)
- `product_name` - Product name
- `company_name` - Company name (Vita Coco, UNFI, etc.)
- `company_type` - brand, distributor, retailer, manufacturer, wholesaler
- `region` - Geographic market
- `product_category` - Product category
- `price` - Price (if available)
- `ingredients` - Ingredient list (if available)
- `url` - Source URL
- `relevance_score` - 1-10 (how relevant to your market)

**Filter by `company_type` to analyze**:
- `brand` → Competitors
- `distributor` → Potential distribution partners  
- `retailer` → Retail channels
- `manufacturer` → Manufacturing partners
- `wholesaler` → Wholesale channels

## Use Cases

### 1. Competitive Positioning

**Goal:** Understand competitor products to position your brand

**Steps:**
1. Run full workflow: `python scraper\main.py --brand-file Brand.md`
2. Open `company_products.csv`
3. Filter by `company_type = "brand"` to see competitors
4. Compare your `products.csv` with competitor products
5. Identify unique selling points (USPs)

**Example Analysis:**
```python
import pandas as pd

# Load your products
yours = pd.read_csv("output/products.csv")

# Load competitor products
companies = pd.read_csv("output/company_products.csv")
competitors = companies[companies['company_type'] == 'brand']

# Compare ingredients
print("Your products:", yours['ingredients'].unique())
print("Competitor products:", competitors['ingredients'].unique())
```

**Insight:**
- Your KOH Coconut: 100% pure, no additives
- Vita Coco: Contains added sugar
- **USP:** "Only brand with truly 100% coconut water"

### 2. Sales Prospecting

**Goal:** Find which distributors/retailers to contact first

**Steps:**
1. Run scraper (automatically generates everything)
2. Open `company_products.csv`
3. Filter by `company_type = "distributor"` or `"retailer"`
4. Review their product portfolios
5. Target companies with gaps you can fill

**Example:**
```python
import pandas as pd

# Load company data
companies = pd.read_csv("output/company_products.csv")

# Find distributors
distributors = companies[companies['company_type'] == 'distributor']

# Group by distributor to see their portfolios
portfolios = distributors.groupby('company_name')['product_category'].unique()

print("UNFI carries:", portfolios['UNFI'])
# Output: ['coconut water', 'juice', 'energy drinks']
# Missing: aloe vera drinks!
```

**Action:** Pitch VIVALOE to UNFI as portfolio expansion in functional beverages.

### 3. Market Gap Analysis

**Goal:** Find underserved product categories

**Steps:**
1. Run scraper to get all industry products
2. Analyze `company_products.csv`
3. Count products by category
4. Identify saturated vs. underserved categories

**Example:**
```python
import pandas as pd

products = pd.read_csv("output/company_products.csv")

# Count by category
category_counts = products['product_category'].value_counts()
print(category_counts)

# Output:
# coconut water: 45 products (saturated!)
# aloe vera drinks: 5 products (opportunity!)
```

**Strategy:** Focus marketing on aloe vera drinks (less competition).

### 4. Pricing Strategy

**Goal:** Competitive pricing analysis

**Steps:**
1. Run scraper
2. Extract pricing from `company_products.csv`
3. Filter by competitors (brands in same category)
4. Calculate average market price

**Example:**
```python
import pandas as pd

products = pd.read_csv("output/company_products.csv")

# Filter coconut water brands with prices
coconut_brands = products[
    (products['company_type'] == 'brand') & 
    (products['product_category'] == 'coconut water') &
    (products['price'].notna())
]

avg_price = coconut_brands['price'].mean()
print(f"Average market price: ${avg_price:.2f}")
```

**Decision:** Price KOH Coconut at $2.99 (slightly below $3.50 average) for competitive entry.

## Best Practices

### Scraping Frequency

- **Industry company search:** Quarterly (new companies emerge)
- **Company products:** Monthly (track product launches)  
- **Your products + policies:** Weekly (stay updated)
- **Full run:** Monthly for comprehensive intelligence updates

### Data Management

1. **Version control:** Keep dated folders
   ```
   output_2024_11/
   output_2024_12/
   ```

2. **Compare over time:**
   ```bash
   # Compare company products month-to-month
   diff output_2024_11/company_products.csv output_2024_12/company_products.csv
   ```

3. **Load into database:** Use the 3 main deliverable files
   - `company_profiles.json` → Companies table
   - `trade_policy_report.json` → Policies table
   - `product_tariff_report.json` → Tariffs table

### Optimization Tips

- **First run:** Use `--debug` to verify sites are scrapable
- **Faster runs:** Edit `initial_company_list.json` to remove bad URLs before scraping
- **Code tweaking:** Adjust `max_per_site=20` in code for deeper/shallower scraping
- **Selective scraping:** Filter `initial_company_list.csv` by relevance_score ≥ 8 before scraping

## Troubleshooting

### "No initial_company_list.json found"

**Issue:** Company scraping phase can't find the company list.

**Solution:** This shouldn't happen in normal workflow (list is auto-generated). If it does:
- Check that Phase 3 completed successfully
- Look for error messages during company search
- Re-run the full scraper

### "Failed to scrape company site"

**Reasons:**
- Site blocks scrapers (403/429 errors)
- Site uses JavaScript rendering (content not in HTML)
- Invalid URL from LLM
- Site temporarily down

**Solutions:**
- Check URL manually in browser
- Remove problematic URLs from `initial_company_list.json` and re-run
- Use `--debug` to see detailed errors:
  ```bash
  python scraper\main.py --brand-file Brand.md --debug
  ```

### "LLM API quota exceeded"

**Issue:** OpenAI API key has insufficient credits/quota.

**Solutions:**
- Check OpenAI billing: https://platform.openai.com/account/billing
- Cached checkpoint files prevent unnecessary re-running of LLM
- Model used: `gpt-4o-mini` (most cost-effective)
- Typical cost: ~$0.10-0.20 per full run

### "Extraction quality is poor"

**Issue:** LLM not extracting products correctly from websites.

**Solutions:**
- Check `ai_extracted_structured_data.json` to see what was extracted
- Review `crawled_site_content_raw.json` to see what HTML was captured
- Some sites may need manual URL adjustment in `initial_company_list.json`
- Sites with heavy JavaScript may not scrape well (look for static pages)

## Cost Estimates

### LLM API Costs (OpenAI with gpt-4o-mini)

- **Product config extraction:** ~$0.01 per run
- **Industry company search:** ~$0.01-0.05 per run (generates 20-30 companies)
- **HS code determination:** ~$0.02 per run
- **Product extraction (your sites):** ~$0.02-0.05 per run
- **Company product extraction:** ~$0.05-0.10 per run (depends on # of companies)
- **Optional ingredient extraction:** ~$0.005 per product (if --use-llm-ingredients enabled)

**Total for full run:** ~$0.10-0.25

**Scraping costs:** FREE (no API needed, just HTTP requests)

### Tips to Minimize Costs

- Cached results are reused (won't re-extract if files exist)
- Remove low-relevance companies from `initial_company_list.json` before scraping
- Disable `--use-llm-ingredients` unless needed (HTML parsing is usually sufficient)
- `gpt-4o-mini` is already the most cost-effective model

---

## Summary: How to Run the Full Process

### Complete Workflow in One Command

```bash
# Step 1: Make sure Brand.md exists and .env has OPENAI_API_KEY

# Step 2: Run everything
python scraper\main.py --brand-file Brand.md

# Optional: Enable debug mode
python scraper\main.py --brand-file Brand.md --debug

# Optional: Use LLM for ingredient extraction
python scraper\main.py --brand-file Brand.md --use-llm-ingredients
```

### What You Get

After ~5-15 minutes (depending on # of websites), you'll have:

✅ **Your product intelligence** - `products.json`  
✅ **Policy & tariff data** - `trade_policy_report.json`  
✅ **Industry companies** - `initial_company_list.json`  
✅ **Company products** - `company_products.json`  
✅ **Structured deliverables** - 3 database-ready JSON files  

### Next Steps

1. ✅ Run the complete workflow
2. 📊 Open CSV files in Excel/Google Sheets for quick analysis
3. 🎯 Filter `company_products.csv` by `company_type` to find:
   - Competitors (type = "brand")
   - Distribution partners (type = "distributor")
   - Retail channels (type = "retailer")
4. 💡 Use insights to:
   - Position your products competitively
   - Target high-relevance distributors
   - Identify market gaps
   - Set competitive pricing
5. 🔄 Schedule monthly runs to track market changes
6. 💾 Load final deliverables into your database

---

**Questions?** Check the main [README.md](README.md) for more details.
