# Market Recommendations Feature

## Overview

The Market Recommendations feature uses AI (LLM) to analyze your Brand.md file and generate intelligent recommendations for:

1. **Potential Buyers** - Retailers, distributors, and wholesalers that could sell your products
2. **Competitors** - Companies with similar products that you should monitor

Each recommendation includes:
- Company name and type
- Primary website URL
- Products page URL (for scraping competitor products)
- Relevance score (1-10)
- Reason for recommendation

## How It Works

The LLM analyzes your Brand.md to understand:
- Your product categories (e.g., coconut water, aloe vera drinks, functional teas)
- Target markets and regions (e.g., United States, Canada, Europe)
- Distribution requirements (e.g., container-level importers, HORECA channels)
- Current market presence

Based on this analysis, it recommends:
- **Buyers**: Companies that fit your distribution model and target markets
- **Competitors**: Brands with similar products in your target regions

## Usage

### Option 1: Integrated with Main Scraper

When you run the main scraper, market recommendations are automatically generated in Phase 3:

```bash
python scraper/main.py --brand-file Brand.md --provider openai
```

This will create:
- `output/market_recommendations.json` - Full recommendations with all data
- `output/potential_buyers.csv` - List of potential buyers/retailers
- `output/competitors.csv` - List of competitor brands

**Caching**: Once generated, recommendations are cached. Delete `market_recommendations.json` to regenerate.

### Option 2: Standalone Script

To generate only market recommendations without running the full scraper:

```bash
python scraper/market_recommendations.py --brand-file Brand.md --provider openai
```

**Arguments**:
- `--brand-file`: Path to your Brand.md file (required)
- `--provider`: LLM provider (`openai` or `azure`, default: `openai`)
- `--outdir`: Output directory (default: `output`)

## Output Files

### 1. market_recommendations.json

Complete JSON with all recommendations:

```json
{
  "potential_buyers": [
    {
      "name": "UNFI (United Natural Foods Inc)",
      "type": "distributor",
      "region": "United States",
      "website": "https://www.unfi.com",
      "products_url": "https://www.unfi.com/products",
      "reason": "Major natural foods distributor covering all US regions...",
      "relevance_score": 9
    }
  ],
  "competitors": [
    {
      "name": "Vita Coco",
      "product_category": "coconut water",
      "region": "Global",
      "website": "https://www.vitacoco.com",
      "products_url": "https://www.vitacoco.com/products",
      "reason": "Leading coconut water brand globally...",
      "relevance_score": 10
    }
  ],
  "analysis_summary": {
    "target_regions": ["United States", "Canada", "Europe"],
    "product_categories": ["coconut water", "aloe vera drinks"],
    "distribution_priorities": ["Direct retail", "Distributors", "HORECA"]
  }
}
```

### 2. potential_buyers.csv

CSV format for easy import into CRM or spreadsheet:

| name | type | region | website | products_url | reason | relevance_score |
|------|------|--------|---------|--------------|--------|-----------------|
| UNFI | distributor | United States | https://www.unfi.com | ... | Major distributor... | 9 |

### 3. competitors.csv

CSV format of competitor brands:

| name | product_category | region | website | products_url | reason | relevance_score |
|------|------------------|--------|---------|--------------|--------|-----------------|
| Vita Coco | coconut water | Global | https://www.vitacoco.com | ... | Leading brand... | 10 |

## Use Cases

### 1. Sales & Business Development
- Export `potential_buyers.csv` to your CRM
- Sort by `relevance_score` to prioritize outreach
- Use `products_url` to research each buyer's current portfolio

### 2. Competitive Intelligence
- Use `competitors.csv` to track competitor brands
- Scrape competitor `products_url` to monitor their offerings
- Analyze their market positioning and pricing

### 3. Market Research
- Understand which companies operate in your target markets
- Identify distribution gaps and opportunities
- Discover new potential partners

## Automated Scraping Workflow

### Two-Step Process

**Step 1: Generate Recommendations** (uses LLM)
```bash
python scraper/market_recommendations.py --brand-file Brand.md
```

This creates:
- `market_recommendations.json`
- `potential_buyers.csv` 
- `competitors.csv`

**Step 2: Scrape Recommended Sites** (automated scraping)
```bash
python scraper/main.py --brand-file Brand.md --scrape-market-intel
```

This will:
1. Load `market_recommendations.json`
2. Automatically scrape top 10 competitors' product pages
3. Automatically scrape top 10 buyers' product portfolios
4. Save everything with metadata

### Output Files from Scraping

After running with `--scrape-market-intel`, you'll get:

**Competitor Intelligence:**
- `competitor_products.json` - Full competitor product data
- `competitor_products.csv` - Spreadsheet format with fields:
  - `product_name`, `ingredients`, `price`
  - `competitor_name`, `competitor_category`, `competitor_region`
  - `relevance_score`, `data_type`

**Buyer Intelligence:**
- `buyer_products.json` - Products from buyer portfolios
- `buyer_products.csv` - Spreadsheet format with fields:
  - `product_name`, `ingredients`, `price`
  - `buyer_name`, `buyer_type`, `buyer_region`
  - `relevance_score`, `data_type`

## Example Workflow

### Quick Start (Automated)

1. **Generate Recommendations**:
   ```bash
   python scraper/market_recommendations.py --brand-file Brand.md
   ```

2. **Review Recommendations**:
   - Open `potential_buyers.csv` and `competitors.csv`
   - Check relevance scores and URLs
   - Edit if needed (remove invalid URLs)

3. **Scrape All Recommended Sites** (NEW!):
   ```bash
   python scraper/main.py --brand-file Brand.md --scrape-market-intel
   ```

4. **Analyze Results**:
   - `competitor_products.csv` - What are competitors offering?
   - `buyer_products.csv` - What products do buyers currently carry?
   - Compare ingredients, pricing, positioning

5. **Business Actions**:
   - Use competitor data for product positioning
   - Identify gaps in buyer portfolios
   - Update CRM with buyer information
   - Prepare sales materials based on insights

### Manual Workflow (If URLs Need Customization)

If you want to scrape specific sites not in the recommendations:

```bash
python scraper/main.py --brand-file Brand.md --sites https://competitor1.com/products https://competitor2.com/shop
```

## Tips

- **Re-generate periodically**: Run quarterly to discover new players
- **Update Brand.md**: Keep your brand info current for better recommendations
- **Verify URLs**: LLM-generated URLs are usually correct but double-check before scraping
- **Geographic focus**: Recommendations prioritize regions mentioned in Brand.md
- **Scoring**: Relevance scores help prioritize—focus on 8+ for best matches

## Customization

To customize recommendations, edit the prompt in `scraper/prompts.py`:

```python
RECOMMEND_BUYERS_COMPETITORS_PROMPT = """
# Modify guidelines here
- Add specific distributor types you're looking for
- Adjust geographic priorities
- Change scoring criteria
"""
```

## Requirements

- OpenAI API key (or Azure OpenAI)
- `Brand.md` file with your brand information
- Required Python packages: `openai`, `pandas`, `python-dotenv`

## Costs

This feature uses LLM API calls:
- Estimated cost: ~$0.01-0.05 per run (depends on Brand.md length)
- Uses `gpt-4o-mini` by default for cost-efficiency
- Results are cached to avoid repeated charges

---

**Questions or issues?** Check the main README or create an issue.
