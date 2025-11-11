# Babi Product Intelligence Scraper

Automated scraper to extract ingredient data from Babi's product websites and related policy/tariff information.

## What It Does
## Pipeline one (user product tariff scraping)
### Phase 1: Product Scraping
Scrapes your actual product websites:
- **KOH Coconut** (Taiwan + International sites)
- **VIVALOE** (Aloe Vera drinks)
- **NOYU Teas** (Functional teas)

**Extracts:**
- Product names
- Ingredients (primary focus)
- Descriptions
- Volume/size info

### Phase 2: Policy & Tariff Scraping
Based on ingredients found, searches:
- **WTO ePing** - SPS/TBT food safety notifications
- **World Bank WITS** - Global tariff data
- **WTO Tariff Database** - Official tariff schedules

**For target markets:**
United States, Canada, Ireland, UK, Germany, France, China, Hong Kong, Cambodia, Guam


## Pipeline 2 (Market Intelligence)
### Phase 1: Industry Company Search (LLM-powered)
AI-powered company discovery using Brand.md:
- **🤖 LLM analyzes Brand.md** to identify companies in the same industry/field
- **🏭 Discovers manufacturers, brands, distributors, retailers, and wholesalers** operating in your market
- **🌍 Targets similar regions** (e.g., US, Canada, Europe, Asia) based on your expansion plans
- **📋 Generates unified company list** without pre-categorizing as buyer/competitor
- **🔗 Provides website URLs** and product page URLs for each company
- **📊 Scores relevance (1-10)** based on similarity to your market space

**Output**: `initial_company_list.json` - Comprehensive list of 20-30 industry companies with:
```json
{
  "industry": "functional beverage industry",
  "search_criteria": {
    "product_categories": ["coconut water", "aloe vera drinks", ...],
    "target_regions": ["United States", "Canada", "Thailand", ...],
    "company_types": ["manufacturer", "brand", "distributor", "retailer"]
  },
  "companies": [
    {
      "name": "Company Name",
      "company_type": "brand|distributor|manufacturer|retailer|wholesaler",
      "website": "https://www.example.com",
      "products_url": "https://www.example.com/products",
      "relevance_score": 9
    }
  ]
}
```

### Phase 2: Company Website Scraping (Automated)
Automatic scraping of discovered companies:
- **🕷️ Scrapes product pages** from all companies in `initial_company_list.json`
- **📦 Extracts product details** (names, prices, ingredients, descriptions)
- **🏷️ Preserves company metadata** (type, region, relevance score)
- **💾 Stores raw HTML content** for future analysis

**Output**: `company_products.json` and `company_products.csv` with competitor intelligence

**See [MARKET_RECOMMENDATIONS.md](MARKET_RECOMMENDATIONS.md) and [SCRAPING_WORKFLOW.md](SCRAPING_WORKFLOW.md) for details.**

## Quick Start

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Set OpenAI API Key
```powershell
# PowerShell
$env:OPENAI_API_KEY = "your-api-key-here"

# Or create a .env file
echo OPENAI_API_KEY=your-key-here > .env
```

### 3. Run the Scraper
```powershell
python main.py --brand-file ../Brand.md
```

The scraper will:
1. 🤖 Use LLM to extract product config from Brand.md
2. 🕷️ Scrape all product websites
3. 📊 Gather policy/tariff data
4. 💾 Save results to `output/`

## Output Files

| File | Content |
|------|---------|
| `product_config.json` | **LLM-extracted config** from Brand.md |
| `products.json` | All product data (raw) |
| `products.csv` | Product data (Excel-friendly) |
| `nutrition_data.json` | Nutrition facts and technical PDFs |
| **`crawled_site_content_raw.json`** | **Raw HTML from all crawled pages (your brands)** |
| `policy_data.json` | All policy/tariff data (raw) |
| `policy_notifications.csv` | Food safety regulations |
| `tariffs.csv` | Tariff rates by country |
| **`market_recommendations.json`** | **AI-recommended buyers & competitors** |
| **`potential_buyers.csv`** | **Retailers/distributors to target** |
| **`competitors.csv`** | **Competitor brands to monitor** |
| **`competitor_products.json/.csv`** | **Scraped competitor products** |
| **`buyer_products.json/.csv`** | **Buyer product portfolios** |
| **`market_intel_raw_content.json`** | **Raw HTML from competitor/buyer sites** |

## Command Options

```powershell
# Basic run (generates recommendations but doesn't scrape them)
python main.py --brand-file Brand.md

# Scrape market intelligence (competitors + buyers) - NEW!
python main.py --brand-file Brand.md --scrape-market-intel

# Custom output directory
python main.py --brand-file Brand.md --outdir my_folder

# Use Azure OpenAI instead
python main.py --brand-file Brand.md --provider azure

# Enable LLM ingredient extraction (recommended for better results)
python main.py --brand-file Brand.md --use-llm-ingredients

# Full power mode (everything enabled)
python main.py --brand-file Brand.md --scrape-market-intel --use-llm-ingredients --debug
```

### 🆕 Market Intelligence Commands

```powershell
# Step 1: Generate buyer/competitor recommendations only
python market_recommendations.py --brand-file Brand.md

# Step 2: Scrape the recommendations
python main.py --brand-file Brand.md --scrape-market-intel
```

### 🤖 LLM Ingredient Extraction

When HTML parsing fails to find ingredients, enable LLM fallback:

```powershell
python main.py --brand-file Brand.md --use-llm-ingredients
```

**Benefits:**
- ✅ 27% → 100% ingredient extraction rate
- ✅ Only ~$0.002 per run (8 products × $0.0002)
- ✅ Automatic fallback when HTML fails
- ✅ Transparent statistics in output

See **[LLM_INGREDIENTS_GUIDE.md](LLM_INGREDIENTS_GUIDE.md)** for details.

## How LLM Configuration Works

### Automatic Extraction from Brand.md

The scraper uses GPT to automatically extract:
```json
{
  "KOH Coconut": {
    "websites": [
      "https://www.kohcoconut.com/home-usa",
      "https://www.kohcoconutworldwide.com"
    ],
    "target_countries": [
      "Ireland", "Guam", "United States", "China", "Hong Kong"
    ],
    "description": "100% coconut water from Thailand"
  },
  "VIVALOE": { ... }
}
```

### Configuration Caching

Once extracted, config is saved to `output/product_config.json`:
- ✅ First run: Uses LLM (requires API)
- ✅ Subsequent runs: Loads from cache (no API needed)
- 🔄 To regenerate: Delete `product_config.json`

### What Gets Extracted?

From Brand.md, the LLM automatically identifies:
1. **Brand names** (KOH Coconut, VIVALOE, NOYU Teas)
2. **Official websites** (all URLs mentioned)
3. **Target countries** (current markets + expansion targets)
4. **Product descriptions** (brief summary)

**No manual configuration needed!** Just update Brand.md and re-run.

### Customizing LLM Prompts

All LLM prompts are stored in `prompts.py` for easy editing:
```python
# prompts.py
EXTRACT_PRODUCT_CONFIG_PROMPT = """..."""
```

To customize extraction behavior:
1. Edit `prompts.py`
2. Re-run scraper (no code changes needed)

## How It Works

### Product Scraping Flow
```
1. Start at each product site homepage
2. Find links containing /product, /shop, /store
3. Extract ingredients using:
   - CSS selectors (.ingredients, #ingredients)
   - JSON-LD structured data
   - Regex patterns for "Ingredients:"
4. Save product data
```

### Policy Scraping Flow
```
1. Extract key ingredients from products
   (coconut, aloe vera, tea, preservatives, etc.)
2. Query WTO ePing API for each ingredient
3. Filter by target countries
4. Fetch tariff rates for HS codes
5. Save policy data
```

## Data Sources

### Product Data (Implemented)
- ✅ www.kohcoconut.com
- ✅ www.kohcoconutworldwide.com
- ✅ www.vivaloeworldwide.com
- ✅ www.noyuteasworldwide.com

### Policy Data (API Integration Required)

#### WTO ePing API
- **Status**: Demo mode (requires registration)
- **Register**: https://epingalert.org/api
- **Docs**: https://epingalert.org/api/docs
- **What it provides**: SPS/TBT notifications on food safety, packaging, labeling

#### World Bank WITS API
- **Status**: Demo mode (requires access)
- **Access**: https://wits.worldbank.org/
- **API**: https://wits.worldbank.org/witsapiintro.aspx
- **What it provides**: Tariff rates, non-tariff measures

#### WTO Tariff Database
- **Status**: Manual lookup needed
- **Access**: https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm
- **What it provides**: Official tariff schedules by country

## Upgrading to Real APIs

### WTO ePing
Replace demo code in `scrape_wto_eping()` (line 162) with:
```python
# Get API key from https://epingalert.org/api
headers = {"Authorization": f"Bearer {API_KEY}"}
response = client.get(base_url, params=params, headers=headers)
```

### WITS Tariff Data
Replace demo code in `scrape_tariff_data()` (line 220) with real WITS API calls.

## Example Output

### products.csv
```csv
brand,product_name,ingredients,volume_ml,url
KOH_INTL,Pure Coconut Water,"100% coconut water",330,https://...
VIVALOE,Aloe Vera Original,"Water, Aloe Vera (15%), Sugar",500,https://...
```

### policy_notifications.csv
```csv
source,notification_id,title,country,type,keyword
WTO ePing,G/SPS/N/USA/3456,Beverage labeling requirements,United States,SPS,coconut water
```

### tariffs.csv
```csv
hs_code,product_type,country,tariff_rate,tariff_type
2009.89,coconut_water,United States,0%,MFN
2202.99,aloe_vera_beverages,Canada,2.5%,MFN
```

## Typical Workflow

### Initial Run
```powershell
# Scrape everything
python main.py
```

### Update Product Data Only
```powershell
# Re-scrape products, skip policy
python main.py --skip-policy
```

### Update Policy Data Only
```powershell
# Use cached products, update policy
python main.py --skip-products
```

## Rate Limiting

- Product scraping: 0.5s delay between requests
- Policy APIs: 1s delay between requests
- Maximum 30 pages per product site

Adjust in `main.py`:
- Line 142: `time.sleep(0.5)` for products
- Line 194: `time.sleep(1)` for policy

## Troubleshooting

### No products found?
- Check if websites are accessible
- Verify product URLs in `PRODUCT_SITES`
- Products might use different URL patterns (edit line 122)

### No ingredients extracted?
- Inspect website HTML manually
- Add custom CSS selectors (line 63-66)
- Ingredients might be in images (not extractable)

### Policy API errors?
- Demo mode activated by default
- Register for real API access (see Data Sources above)
- Check `output/policy_data.json` for error messages

### Dependencies missing?
```powershell
pip install httpx beautifulsoup4 lxml pandas extruct w3lib python-dotenv
```

## Project Structure

```
scraper/
├── main.py              # Main scraper script
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── output/             # Generated data
    ├── products.json
    ├── products.csv
    ├── policy_data.json
    ├── policy_notifications.csv
    └── tariffs.csv
```

## Next Steps

1. **Run initial scrape** to get baseline data
2. **Review `products.csv`** to verify ingredient extraction
3. **Register for policy APIs** for real data:
   - WTO ePing: https://epingalert.org/api
   - WITS: https://wits.worldbank.org/
4. **Schedule regular runs** (weekly/monthly) to track changes
5. **Analyze results** for market insights

## Support

For issues or questions, check:
1. Output files in `output/` for error details
2. Console output for specific errors
3. Website HTML structure (might need selector updates)

---

**Last Updated**: Nov 5, 2025  
**Version**: 2.0 (Simplified workflow)
