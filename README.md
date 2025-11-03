# Web Crawler System for Babi Corporation

This project provides Python web crawlers for extracting trade policy, tariff, and regulatory information for Babi's beverage products:
## auto llm extraction 

## Products
- **KOH Coconut** - 100% coconut water from Thailand
- **VIVALOE** - Aloe Vera drinks with real Aloe Vera  
- **NOYU Teas** - Functional teas and bubble tea

## Scraper Modules

### 1. Trade Policy & Tariff Scraper
Located in: `trade_policy_scraper.py`, `trade_policy_notebook.py`

Monitors regulatory requirements and tariffs affecting Babi's products across international markets.

## Data Sources

### Policy & Tariff Data (Implemented)

#### USA
* **U.S. Census Bureau's USA Trade Online** - U.S. import tariffs and trade statistics
e
#### Global
* **WTO ePing (SPS & TBT)** - Food safety and technical barrier notifications
  * Tracks regulations on food, packaging, additives, labeling across countries
* **World Bank WITS (UNCTAD TRAINS)** - Global tariff and non-tariff measures
* **WTO Tariff & Trade Data** - Official tariff schedules and import data

### Trade Intelligence Data (Future)
* Panjiva (S&P Global)
* ImportGenius
* Piers (IHS Markit)
* Volza
* Trademap (ITC)

## Quick Start

### Trade Policy Scraper

```bash
# 1. Upload files to Databricks DBFS
dbfs cp trade_policy_schema.py dbfs:/FileStore/babi_scraper/
dbfs cp trade_policy_scraper.py dbfs:/FileStore/babi_scraper/

# 2. Create cluster (Runtime 13.3 LTS, 2-4 workers)
# 3. Install libraries: beautifulsoup4, requests, lxml
# 4. Create notebook from trade_policy_notebook.py
# 5. Run all cells
```

### Output
- **Delta Tables**: `babi_sps_tbt_notifications`, `babi_tariff_rates`
- **CSV Exports**: Tariff summaries, high-priority regulatory alerts

## Documentation

- **[Trade Policy Scraper Guide](TRADE_POLICY_README.md)** - Complete documentation
- **[Brand Information](Brand.md)** - Babi's products and markets

## Key Features

### Ingredient Monitoring
- Tracks restrictions on coconut water, aloe vera, tea ingredients
- Detects banned/restricted substances (e.g., aloin in aloe vera)
- Monitors preservative and additive regulations

### Tariff Analysis
- Collects MFN rates, preferential rates, FTA rates
- Covers priority markets: USA, Canada, Europe
- Tracks VAT and excise taxes

### Regulatory Alerts
- SPS (food safety) notifications
- TBT (technical barriers) notifications
- Comment deadlines for new regulations
- Compliance requirements by country

## Product HS Codes

| Product | HS Code | Description |
|---------|---------|-------------|
| KOH Coconut | 2009.89 | Coconut water, not concentrated |
| VIVALOE | 2202.99 | Aloe vera beverages, non-alcoholic |
| NOYU Teas | 2202.10 | Tea-based beverages, ready to drink |

## Target Markets

### High Priority
- **United States** - Sacramento warehouse, direct distribution
- **Canada** - Existing VIVALOE market (Montreal), expansion target

### Medium Priority  
- **Ireland** - Existing KOH market
- **United Kingdom, Germany, France** - European expansion

### Expansion
- **China, Hong Kong** - Existing KOH markets
- **Cambodia** - Existing VIVALOE market
- **Guam** - Existing KOH market

## Files

### Core Scraper
- `trade_policy_schema.py` - Data schemas and configurations
- `trade_policy_scraper.py` - Scraping engine for Databricks
- `trade_policy_notebook.py` - Databricks notebook workflow

### Legacy/Reference
- `databricks_schema.py` - Partner/distributor schemas (archived)
- `databricks_scraper.py` - Partner scraper (archived)
- `web_crawler_utils.py` - General web scraping utilities
- `crawler.py` - Example crawler implementation

### Documentation
- `TRADE_POLICY_README.md` - Trade policy scraper guide
- `Brand.md` - Babi company and product information
- `requirements_databricks.txt` - Python dependencies

## License

Internal use only - Babi Corporation


## Road Map
* Phase 1 ( Foundations & Backend Setup )
    - Design Database Schema (user, field, product, country, policy/tariff)

* Phase 2 ( Initial Data Ingestion )
    - Develop a targeted web scraper
    - Build an internal manual data entry form 

* Phase 3 ( The Dashboard MVP )
    - Implement simple user login/authentication 
    - Create a basic dashboard UI 
    - Display all companies in a clean, filterable table