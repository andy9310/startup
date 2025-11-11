# Quick Start - How to Run the Full Process

## TL;DR - Run Everything in One Command

```bash
python scraper\main.py --brand-file Brand.md
```

That's it! Everything runs automatically. ✅

---

## Prerequisites

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up OpenAI API Key

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-your-api-key-here
```

Get your API key from: https://platform.openai.com/api-keys

### 3. Create Brand.md

Create a `Brand.md` file with your brand information:

```markdown
# KOH Coconut

## Products
- **KOH Coconut Water** 
  - Website: https://kohcoconut.com
  - Description: 100% pure coconut water

## Target Markets
- United States
- Canada
- Germany

## Product Categories
- Coconut water
- Functional beverages
```

---

## Run the Scraper

```bash
cd c:\Users\user\Desktop\startup\startup
python scraper\main.py --brand-file Brand.md
```

### What Happens

The scraper will automatically:

1. ✅ Extract your product config from Brand.md
2. ✅ Scrape your product websites
3. ✅ Scrape policy & tariff data
4. ✅ Search for industry companies (20-30 companies discovered)
5. ✅ Scrape company websites for products
6. ✅ Generate 3 final deliverable files

**Time:** 5-15 minutes (depending on # of websites)  
**Cost:** ~$0.10-0.25 in OpenAI API credits

---

## Check the Results

### Main Output Files

After the scraper finishes, check these files:

#### Your Products
```bash
output/products.csv
```
Open in Excel to see your products with ingredients, volumes, etc.

#### Industry Companies
```bash
output/initial_company_list.csv
```
See 20-30 companies in your industry (brands, distributors, retailers).

#### Company Products
```bash
output/company_products.csv
```
See products from all discovered companies. Filter by:
- `company_type = "brand"` → Your competitors
- `company_type = "distributor"` → Distribution partners
- `company_type = "retailer"` → Retail channels

#### Final Deliverables (Database-Ready)
```bash
output/company_profiles.json          # Company intelligence
output/trade_policy_report.json       # Policy analysis
output/product_tariff_report.json     # Tariff analysis
```

---

## Optional Flags

### Debug Mode

See detailed crawling information:

```bash
python scraper\main.py --brand-file Brand.md --debug
```

### Use LLM for Ingredients

Use AI to extract ingredients when HTML parsing fails (costs extra):

```bash
python scraper\main.py --brand-file Brand.md --use-llm-ingredients
```

### Custom Output Directory

Save results to a different folder:

```bash
python scraper\main.py --brand-file Brand.md --outdir custom_output
```

---

## Quick Analysis Examples

### Find Your Competitors

```python
import pandas as pd

# Load company products
companies = pd.read_csv("output/company_products.csv")

# Filter to just brands (competitors)
competitors = companies[companies['company_type'] == 'brand']

# Sort by relevance
competitors = competitors.sort_values('relevance_score', ascending=False)

print(competitors[['company_name', 'product_name', 'price', 'relevance_score']])
```

### Find Distribution Partners

```python
import pandas as pd

companies = pd.read_csv("output/company_products.csv")

# Filter to distributors
distributors = companies[companies['company_type'] == 'distributor']

# See their product portfolios
portfolios = distributors.groupby('company_name')['product_category'].unique()

for distributor, categories in portfolios.items():
    print(f"{distributor}: {', '.join(categories)}")
```

### Pricing Analysis

```python
import pandas as pd

products = pd.read_csv("output/company_products.csv")

# Filter to coconut water brands with prices
coconut_brands = products[
    (products['company_type'] == 'brand') & 
    (products['product_category'] == 'coconut water') &
    (products['price'].notna())
]

# Calculate average market price
avg_price = coconut_brands['price'].mean()
print(f"Average market price: ${avg_price:.2f}")
```

---

## Troubleshooting

### "OpenAI API key not found"

**Solution:** Make sure `.env` file exists with `OPENAI_API_KEY=sk-...`

### "Failed to scrape website"

**Reasons:**
- Site blocks scrapers (403 error)
- Site uses JavaScript (content not in HTML)
- Invalid URL

**Solution:** Use `--debug` to see what went wrong:
```bash
python scraper\main.py --brand-file Brand.md --debug
```

### "LLM API quota exceeded"

**Solution:** Check your OpenAI billing at https://platform.openai.com/account/billing

---

## Next Steps

1. ✅ Run the scraper
2. 📊 Open `company_products.csv` in Excel
3. 🎯 Filter by `company_type` to analyze competitors, distributors, retailers
4. 💡 Use insights for:
   - Competitive positioning
   - Sales prospecting
   - Market gap analysis
   - Pricing strategy
5. 🔄 Schedule monthly runs to track changes

---

## Full Documentation

For detailed workflow, use cases, and examples:
- **Complete guide:** [SCRAPING_WORKFLOW.md](SCRAPING_WORKFLOW.md)
- **Market intelligence:** [MARKET_RECOMMENDATIONS.md](MARKET_RECOMMENDATIONS.md)
- **Data flow:** [DATA_FLOW_EXPLANATION.md](DATA_FLOW_EXPLANATION.md)
- **Main README:** [README.md](README.md)

---

**Questions?** Everything is automated. Just run the command and wait for results! 🚀
