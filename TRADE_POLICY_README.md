# Babi Trade Policy & Tariff Scraper

A Databricks-integrated scraper for collecting regulatory requirements, tariffs, and trade policies affecting Babi's beverage products across international markets.

## 🎯 Purpose

Monitor and collect trade policy data to ensure compliance and identify market opportunities for:
- **KOH Coconut** - 100% coconut water from Thailand
- **VIVALOE** - Aloe Vera drinks with real Aloe Vera
- **NOYU Teas** - Functional teas and bubble tea

## 📊 Data Sources

### 1. WTO ePing (SPS & TBT Notifications)
- **URL**: https://epingalert.org/
- **Data**: Food safety (SPS) and technical barrier (TBT) notifications
- **Focus**: Ingredient restrictions, labeling requirements, packaging regulations
- **Coverage**: Global (all WTO members)

### 2. U.S. Census Bureau - USA Trade Online
- **URL**: https://usatrade.census.gov/
- **Data**: U.S. import tariffs and trade statistics
- **Focus**: Tariff rates for beverage imports to USA
- **Coverage**: United States

### 3. World Bank WITS (UNCTAD TRAINS)
- **URL**: https://wits.worldbank.org/
- **Data**: Tariff and non-tariff measures globally
- **Focus**: MFN rates, preferential rates, trade barriers
- **Coverage**: 180+ countries

### 4. WTO Tariff Download Facility
- **URL**: https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm
- **Data**: Official WTO tariff schedules
- **Focus**: Bound rates, applied rates
- **Coverage**: All WTO members

## 🏗️ Architecture

### Components

1. **`trade_policy_schema.py`** - Data schemas
   - Trade policy schema (SPS/TBT notifications)
   - Tariff rate schema
   - Product HS code mappings
   - Target country configurations
   - Ingredient watch lists

2. **`trade_policy_scraper.py`** - Scraping engine
   - WTO ePing scraper
   - USA Trade Online scraper
   - World Bank WITS scraper
   - WTO tariff data scraper
   - Ingredient restriction detection
   - Product relevance analysis

3. **`trade_policy_notebook.py`** - Databricks notebook
   - Complete workflow
   - Data analysis and visualization
   - Export functionality
   - Summary reporting

## 📦 Product HS Codes

### KOH Coconut
- **Primary HS Code**: 2009.89
- **Description**: Coconut water, not concentrated, not containing added sugar
- **Alternative Codes**: 2009.81, 2202.99

### VIVALOE
- **Primary HS Code**: 2202.99
- **Description**: Aloe vera beverages, non-alcoholic
- **Alternative Codes**: 2106.90, 1302.19

### NOYU Teas
- **Primary HS Code**: 2202.10
- **Description**: Tea-based beverages, ready to drink
- **Alternative Codes**: 0902.30, 2101.20

## 🌍 Target Markets

### High Priority
- **United States** - Sacramento warehouse, direct distribution
- **Canada** - Existing VIVALOE market (Montreal), expansion target

### Medium Priority
- **Ireland** - Existing KOH market
- **United Kingdom** - European expansion
- **Germany** - European expansion
- **France** - European expansion

### Expansion Markets
- **China** - Existing KOH market
- **Hong Kong** - Existing KOH market
- **Cambodia** - Existing VIVALOE market
- **Guam** - Existing KOH market

## 🔍 Ingredient Watch List

### Coconut Water
- Coconut water/juice/extract
- Preservatives
- Sugar content limits
- Sodium content limits

### Aloe Vera
- Aloe vera / Aloe barbadensis
- **Aloin** (restricted compound)
- **Anthraquinone** (restricted in some countries)
- Artificial aloe (banned in some markets)
- Preservatives

### Tea
- Tea extract
- Caffeine content limits
- Sugar content limits
- Artificial flavors
- Colorants
- Bubble tea ingredients (tapioca pearls)

## 🚀 Quick Start

### 1. Upload Files to Databricks

```bash
# Upload to DBFS
dbfs cp trade_policy_schema.py dbfs:/FileStore/babi_scraper/
dbfs cp trade_policy_scraper.py dbfs:/FileStore/babi_scraper/
```

### 2. Create Cluster

- **Runtime**: 13.3 LTS or higher
- **Workers**: 2-4
- **Libraries**: beautifulsoup4, requests, lxml

### 3. Create Notebook

1. Create new Python notebook
2. Copy content from `trade_policy_notebook.py`
3. Run all cells

### 4. View Results

```python
# Query Delta tables
spark.sql("SELECT * FROM babi_sps_tbt_notifications").show()
spark.sql("SELECT * FROM babi_tariff_rates").show()
```

## 📊 Output Data

### Delta Tables

#### `babi_sps_tbt_notifications`
- Notification ID and number
- Notifying country
- Title and description
- Product relevance (KOH, VIVALOE, NOYU)
- Affected ingredients
- Important dates (notification, comment deadline, adoption)
- Status and contact information

#### `babi_tariff_rates`
- Country and HS code
- Product description
- MFN rate, preferential rate, FTA rate
- VAT and excise tax
- Product type and relevant brand
- Data source and effective date

### CSV Exports

1. **`tariff_summary.csv`** - Tariff rates by country and product
2. **`high_priority_notifications.csv`** - Urgent regulatory alerts

## 📈 Use Cases

### 1. Compliance Monitoring
- Track new ingredient restrictions
- Monitor labeling requirement changes
- Identify banned substances
- Track certification requirements

### 2. Market Entry Analysis
- Compare tariff rates across countries
- Identify low-tariff markets
- Assess regulatory barriers
- Evaluate compliance costs

### 3. Risk Management
- Early warning for regulatory changes
- Track comment deadlines for new regulations
- Monitor competitor compliance issues
- Identify supply chain risks

### 4. Product Development
- Understand ingredient limitations by market
- Design compliant formulations
- Plan packaging and labeling
- Identify certification needs

## 🔄 Workflow

### Weekly Monitoring
1. Run scraper to collect new notifications
2. Filter for high-priority alerts
3. Review ingredient restrictions
4. Check comment deadlines
5. Alert regulatory team

### Monthly Analysis
1. Analyze tariff trends
2. Identify new market opportunities
3. Update compliance documentation
4. Review competitor actions

### Quarterly Review
1. Comprehensive market analysis
2. Update product formulations if needed
3. Assess new market entry feasibility
4. Review and update HS code mappings

## ⚠️ Important Notes

### Data Access Limitations

1. **WTO ePing**: Public API available, but rate-limited
2. **USA Trade Online**: Requires registration for full access
3. **World Bank WITS**: Public API with usage limits
4. **WTO Tariff Data**: Downloadable files, updated periodically

### Implementation Notes

The current implementation provides **structure and templates**. For production use:

1. **WTO ePing**: Implement API integration (https://epingalert.org/api)
2. **USA Trade Online**: Register and use official data downloads
3. **WITS**: Use official API (https://wits.worldbank.org/API/V1/)
4. **WTO Tariff**: Download and parse official CSV/Excel files

### Rate Limiting

- Implement delays between requests (2-5 seconds)
- Use session management for cookies
- Respect robots.txt
- Monitor API usage limits

## 🛠️ Customization

### Add New Target Country

Edit `trade_policy_schema.py`:

```python
TARGET_COUNTRIES = {
    "HIGH_PRIORITY": [
        {"code": "MX", "name": "Mexico", "region": "North America"},
    ]
}
```

### Add New Ingredient to Watch List

```python
INGREDIENT_WATCH_LIST = {
    "COCONUT_WATER": [
        "new_ingredient_to_monitor",
    ]
}
```

### Modify HS Codes

```python
BABI_PRODUCT_HS_CODES = {
    "NEW_PRODUCT": {
        "primary": "1234.56",
        "description": "Product description",
        "keywords": ["keyword1", "keyword2"]
    }
}
```

## 📅 Scheduling

### Recommended Schedule

- **Weekly**: Monitor new SPS/TBT notifications
- **Monthly**: Update tariff data
- **Quarterly**: Comprehensive market analysis

### Databricks Job Configuration

1. Create job from notebook
2. Schedule: Weekly, Monday 9:00 AM
3. Email notifications: Regulatory team
4. Retry on failure: 2 attempts
5. Timeout: 2 hours

## 📞 Support

### Troubleshooting

**Issue**: No data scraped
- **Solution**: Check data source availability, verify API access

**Issue**: Incorrect product matching
- **Solution**: Update HS codes and keywords in schema

**Issue**: Missing ingredient restrictions
- **Solution**: Enhance ingredient watch list

### Data Quality

- Verify HS code accuracy with customs authorities
- Cross-reference tariff rates with official sources
- Validate ingredient restrictions with legal team
- Update data sources regularly

## 🔗 Useful Resources

### Official Documentation
- [WTO ePing API](https://epingalert.org/api)
- [World Bank WITS API](https://wits.worldbank.org/API/V1/)
- [WTO Tariff Analysis Online](https://tao.wto.org/)
- [UN Comtrade](https://comtrade.un.org/)

### HS Code Resources
- [WCO HS Database](https://www.wcoomd.org/)
- [US HTS](https://hts.usitc.gov/)
- [EU TARIC](https://ec.europa.eu/taxation_customs/dds2/taric/)

### Regulatory Resources
- [FDA Food Safety](https://www.fda.gov/food)
- [EFSA (EU)](https://www.efsa.europa.eu/)
- [Codex Alimentarius](http://www.fao.org/fao-who-codexalimentarius/)

## 📄 License

Internal use only - Babi Trade Policy Intelligence System

---

**Last Updated**: October 2025  
**Version**: 1.0.0
