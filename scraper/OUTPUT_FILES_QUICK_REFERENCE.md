# Output Files Quick Reference

## Three Main Output Files (Production-Ready)

### 🏢 1. company_profiles.json
**Purpose**: Enriched company profiles for database

**Tables (5)**:
- `company_basic_info` - Core company data (ID, name, type, region)
- `company_fields` - Product categories & expertise
- `company_hq` - Headquarters location
- `company_products` - Scraped products (with prices, ingredients)
- `company_branches` - Target market presence

**Key Fields**:
```json
{
  "company_id": "COMP_001",
  "name": "Vita Coco",
  "company_type": "brand|distributor|manufacturer|retailer",
  "region": "United States",
  "relevance_score": 10
}
```

**Use Cases**:
- Populate company database
- Company discovery dashboard
- Competitor analysis
- Partner identification

---

### 🌍 2. trade_policy_report.json
**Purpose**: Trade policies by route (from_country → to_country)

**Structure**:
```json
{
  "trade_routes": [
    {
      "from_country": "Exporting Country",
      "to_country": "United States",
      "policies": [
        {
          "policy_type": "Non-Tariff Barrier",
          "regulation_title": "Labeling Requirements",
          "regulation_code": "G/SPS/N/USA/3456",
          "product_keyword": "coconut water",
          "issue_date": "2024-10-15"
        }
      ]
    }
  ],
  "summary_by_country": {...}
}
```

**Use Cases**:
- Trade compliance checking
- Regulatory requirement analysis
- Market entry planning
- Risk assessment

---

### 💰 3. product_tariff_report.json
**Purpose**: Item-level tariffs for products × countries

**Structure**:
```json
{
  "product_tariffs": [
    {
      "product_name": "KOH Coconut Water - Original",
      "brand": "KOH Coconut",
      "hs_code": "2009.81",
      "target_country": "United States",
      "tariff_rate": "5.5%",
      "tariff_description": "Coconut water, not concentrated"
    }
  ],
  "summary_by_country": {...},
  "summary_by_hs_code": {...}
}
```

**Use Cases**:
- Import cost calculation
- Pricing strategy
- Landed cost estimation
- Cost comparison across markets

---

## Supporting/Intermediate Files

### Phase Outputs

**Phase 1: Product Scraping**
- `products.json` - Your own products
- `products.csv` - Spreadsheet format
- `crawled_site_content_raw.json` - Raw HTML

**Phase 1B: Company Scraping** (with `--scrape-market-intel`)
- `company_products.json` - Scraped competitor products
- `company_products.csv` - Spreadsheet format
- `company_products_raw_content.json` - Raw HTML

**Phase 2: Policy Data**
- `policy_data.json` - Notifications, tariffs, HS codes
- `policy_notifications.csv` - Spreadsheet format
- `tariffs.csv` - Spreadsheet format

**Phase 3: Company Search**
- `initial_company_list.json` - LLM-generated company list
- `initial_company_list.csv` - Spreadsheet format

---

## File Hierarchy

```
output/
│
├── 📁 MAIN OUTPUTS (for user/database)
│   ├── company_profiles.json ⭐
│   ├── trade_policy_report.json ⭐
│   └── product_tariff_report.json ⭐
│
├── 📁 PHASE 1: Own Products
│   ├── products.json
│   ├── products.csv
│   ├── nutrition_data.json
│   └── crawled_site_content_raw.json
│
├── 📁 PHASE 1B: Company Products
│   ├── company_products.json
│   ├── company_products.csv
│   └── company_products_raw_content.json
│
├── 📁 PHASE 2: Policy Data
│   ├── policy_data.json
│   ├── policy_notifications.csv
│   └── tariffs.csv
│
└── 📁 PHASE 3: Company List
    ├── initial_company_list.json
    └── initial_company_list.csv
```

---

## Quick Access Patterns

### Python
```python
import json
import pandas as pd

# Load main outputs
with open("output/company_profiles.json") as f:
    profiles = json.load(f)

with open("output/trade_policy_report.json") as f:
    policies = json.load(f)

with open("output/product_tariff_report.json") as f:
    tariffs = json.load(f)

# Access tables
companies = pd.DataFrame(profiles['tables']['company_basic_info'])
products = pd.DataFrame(profiles['tables']['company_products'])
```

### Database Loading
```python
# PostgreSQL example
import psycopg2
from psycopg2.extras import execute_values

conn = psycopg2.connect("postgresql://localhost/db")
cur = conn.cursor()

# Load companies
companies = profiles['tables']['company_basic_info']
values = [(c['company_id'], c['name'], c['company_type']) for c in companies]
execute_values(cur, "INSERT INTO companies VALUES %s", values)

conn.commit()
```

---

## Common Queries

### Get all products for a company
```python
company_id = "COMP_001"
products_df = pd.DataFrame(profiles['tables']['company_products'])
company_products = products_df[products_df['company_id'] == company_id]
```

### Get all policies for a country
```python
country = "United States"
route = [r for r in policies['trade_routes'] if r['to_country'] == country][0]
country_policies = route['policies']
```

### Get tariffs for a product
```python
product = "KOH Coconut Water"
tariffs_df = pd.DataFrame(tariffs['product_tariffs'])
product_tariffs = tariffs_df[tariffs_df['product_name'].str.contains(product)]
```

### Get all brands
```python
companies_df = pd.DataFrame(profiles['tables']['company_basic_info'])
brands = companies_df[companies_df['company_type'] == 'brand']
```

---

## Data Flow

```
Brand.md (Input)
    ↓
Phase 1: Scrape Own Products → products.json
Phase 2: Scrape Policy Data → policy_data.json  
Phase 3: Search Companies → initial_company_list.json
Phase 1B: Scrape Companies → company_products.json
    ↓
AGGREGATION & ENRICHMENT
    ↓
company_profiles.json (companies + products)
trade_policy_report.json (policies by route)
product_tariff_report.json (tariffs by product)
    ↓
Database / User Dashboard
```

---

## File Sizes (Typical)

| File | Size | Records |
|------|------|---------|
| company_profiles.json | 500KB - 2MB | 20-30 companies, 100-200 products |
| trade_policy_report.json | 100KB - 500KB | 30-50 policies |
| product_tariff_report.json | 50KB - 200KB | 20-60 tariff entries |
| products.json | 50KB - 200KB | 10-30 products |
| company_products.json | 200KB - 1MB | 100-200 products |
| initial_company_list.json | 30KB - 100KB | 20-30 companies |

---

## Validation Checklist

Before using the files:

✅ Check `metadata.generated_at` is recent  
✅ Verify `total_companies` > 0  
✅ Confirm all tables have records  
✅ Check for null `company_id` values  
✅ Verify `hs_codes_covered` array is populated  
✅ Confirm `target_countries` matches Brand.md  

---

## Generation Command

```bash
# Generate all files
python scraper\main.py --brand-file Brand.md --scrape-market-intel

# Output will show:
# ============================================================
# GENERATING FINAL OUTPUT FILES
# ============================================================
# 
# [Generating] Company Profiles...
#   ✓ Generated 25 company profiles
#   ✓ Created 5 related tables
# 
# ✓ Saved company profiles → output/company_profiles.json
#   📊 Tables: company_basic_info, company_fields, company_hq, ...
```

---

## Key Differences

| Aspect | Intermediate Files | Main Output Files |
|--------|-------------------|-------------------|
| Purpose | Pipeline processing | User/database |
| Structure | Flat arrays | Relational tables |
| Granularity | Raw scraped data | Aggregated & enriched |
| Audience | Developers | End users |
| Usage | Debugging, re-processing | Production |

---

## Next Steps

1. **Review** main output files in `output/` directory
2. **Validate** data quality using provided scripts
3. **Load** into database using PostgreSQL/MySQL scripts
4. **Visualize** in dashboard or BI tool
5. **Iterate** by updating Brand.md and re-running scraper

---

## Support

- Full documentation: `MAIN_OUTPUT_FILES.md`
- Scraper workflow: `SCRAPING_WORKFLOW.md`
- Company search: `REFACTORING_COMPLETE.md`
- Raw content: `RAW_CONTENT_STORAGE.md`
