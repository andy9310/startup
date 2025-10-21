# Babi Sales Intelligence Web Scraper

A Databricks-integrated web scraping system designed to identify and qualify potential business partners for Babi's beverage brands.

## 📋 Overview

### Target Brands
- **KOH Coconut**: 100% coconut water from Thailand
- **VIVALOE**: Aloe Vera drinks with real Aloe Vera
- **NOYU Teas**: Functional teas and bubble tea

### Target Markets
- **Primary**: North America (USA, Canada)
- **Secondary**: Europe
- **Focus Region**: Northern California (Sacramento warehouse)

### Target Partners
1. **Distributors/Wholesalers** - No competing coconut water/aloe vera brands
2. **Retailers** - Direct sales from Sacramento warehouse
3. **HORECA** - Hotels, Restaurants, Food Service (Northern California)
4. **Importers** - International markets with container capacity

## 🏗️ Architecture

### Components

1. **`databricks_schema.py`** - Data schemas for all entities
   - Partner schema
   - Competitor product schema
   - Market intelligence schema
   - Retail location schema
   - Lead scoring criteria

2. **`databricks_scraper.py`** - Core scraping engine
   - Distributed scraping with PySpark
   - Partner information extraction
   - Contact detail parsing
   - Competitive analysis
   - Lead scoring algorithm

3. **`target_urls_config.py`** - Target website configuration
   - Distributor directories
   - Industry-specific sites
   - Regional targets
   - Retail chains
   - HORECA targets

4. **`babi_scraper_notebook.py`** - Databricks notebook
   - Complete workflow
   - Data processing pipeline
   - Quality analysis
   - Export functionality

## 📊 Data Schema

### Partner Schema
```
partner_id              : Unique identifier
company_name            : Company name
business_type           : Distributor, Wholesaler, Retailer, HORECA, Importer
website_url             : Company website
contact_person          : Contact name
email                   : Email address
phone                   : Phone number
address                 : Physical address
city, state, country    : Location details
product_categories      : Product categories handled
has_coconut_water       : Boolean - carries coconut water
has_aloe_vera           : Boolean - carries aloe vera
has_competing_brands    : Boolean - has competing brands
competing_brands        : List of competing brands
distribution_regions    : Distribution coverage
retail_partners         : Major retail partnerships
certifications          : Certifications (FDA, HACCP, etc.)
fit_score               : 0-100 score based on criteria
priority_level          : High, Medium, Low
target_brand            : Best fit Babi brand
market_segment          : Market segment classification
data_quality_score      : Data completeness score
scraped_at              : Timestamp
```

## 🎯 Lead Scoring System

### Scoring Criteria by Segment

#### US Warehouse Distributor (Sacramento)
- No competing coconut water: **25 points**
- No competing aloe vera: **25 points**
- Has major retail channels: **20 points**
- Distribution in California: **15 points**
- 5+ years in business: **10 points**
- Has certifications: **5 points**

#### US HORECA - Northern California
- Within 100km of Sacramento: **30 points**
- High customer traffic: **25 points**
- No competing products: **20 points**
- Health-conscious menu: **15 points**
- Chain location: **10 points**

#### International Importer
- Container capacity (20ft/40ft): **30 points**
- Major retail partners: **25 points**
- Export experience: **20 points**
- Target market presence: **15 points**
- Import licenses: **10 points**

#### Retailer Direct
- Near Sacramento: **25 points**
- No competing brands: **25 points**
- Medium/Large store: **20 points**
- Health food focus: **20 points**
- Multiple locations: **10 points**

### Priority Levels
- **High**: Fit score ≥ 70
- **Medium**: Fit score 40-69
- **Low**: Fit score < 40

## 🚀 Setup in Databricks

### 1. Upload Files to DBFS

```bash
# Upload Python files to DBFS
dbfs cp databricks_schema.py dbfs:/FileStore/babi_scraper/databricks_schema.py
dbfs cp databricks_scraper.py dbfs:/FileStore/babi_scraper/databricks_scraper.py
dbfs cp target_urls_config.py dbfs:/FileStore/babi_scraper/target_urls_config.py
```

### 2. Create Cluster

**Cluster Configuration:**
- **Runtime**: 13.3 LTS or higher
- **Node Type**: Standard_DS3_v2 or similar
- **Workers**: 2-4 (adjust based on URL count)
- **Autoscaling**: Enabled

**Libraries to Install:**
```
beautifulsoup4
requests
lxml
```

### 3. Create Notebook

1. Create new Python notebook in Databricks
2. Copy content from `babi_scraper_notebook.py`
3. Update target URLs in the notebook
4. Run cells sequentially

### 4. Configure Storage

```python
# Set up Delta Lake storage
OUTPUT_PATH = "/dbfs/babi_sales_intelligence/"
DELTA_PATH = "/mnt/delta/babi_sales/"

# Create directories
dbutils.fs.mkdirs(OUTPUT_PATH)
dbutils.fs.mkdirs(DELTA_PATH)
```

## 📝 Usage

### Basic Usage

```python
# Import scraper
from databricks_scraper import BabiSalesIntelligenceScraper

# Initialize
scraper = BabiSalesIntelligenceScraper(spark, output_path="/dbfs/babi_sales/")

# Scrape URLs
target_urls = [
    "https://www.example-distributor.com",
    "https://www.example-wholesaler.com",
]

results_df = scraper.scrape_urls_distributed(target_urls)

# Save to Delta table
scraper.save_to_delta_table(results_df, "babi_sales_partners")
```

### Advanced Usage

```python
# Get priority URLs from config
from target_urls_config import get_priority_urls

priority_urls = get_priority_urls()

# Scrape with custom configuration
scraper = BabiSalesIntelligenceScraper(
    spark=spark,
    output_path="/dbfs/babi_sales/"
)

# Run distributed scraping
results = scraper.scrape_urls_distributed(priority_urls)

# Filter high-priority leads
high_priority = results.filter(col("fit_score") >= 70)

# Export to CSV
high_priority.write.csv("/dbfs/babi_sales/high_priority_leads.csv", header=True)
```

## 📈 Workflow

### 1. Research Phase
- Identify target websites from directories
- Compile URLs in `target_urls_config.py`
- Prioritize based on market segment

### 2. Scraping Phase
- Run Databricks notebook
- Distributed scraping across cluster
- Extract partner information
- Calculate fit scores

### 3. Analysis Phase
- Review data quality scores
- Filter by priority level
- Analyze geographic distribution
- Identify high-fit partners

### 4. Export Phase
- Export high-priority leads to CSV
- Save to Delta Lake for long-term storage
- Integrate with CRM (optional)

### 5. Follow-up Phase
- Sales team contacts high-priority leads
- Update partner status in system
- Track conversion rates

## 🔄 Scheduling

### Create Databricks Job

1. Go to **Workflows** > **Create Job**
2. Select the scraper notebook
3. Configure cluster
4. Set schedule: **Weekly on Monday, 9:00 AM**
5. Add email notifications
6. Enable retry on failure

### Recommended Schedule
- **Weekly**: For ongoing lead generation
- **Monthly**: For comprehensive market scans
- **Ad-hoc**: For specific campaigns or regions

## 📊 Output Tables

### Delta Tables Created

1. **`babi_sales_partners`** - Main partner database
2. **`babi_competitor_products`** - Competitor analysis
3. **`babi_market_intelligence`** - Market insights
4. **`babi_retail_locations`** - HORECA targets

### CSV Exports

1. **`high_priority_leads.csv`** - Fit score ≥ 70
2. **`california_distributors.csv`** - Northern CA focus
3. **`international_importers.csv`** - Export markets
4. **`horeca_targets.csv`** - Hotels, restaurants

## 🎯 Target URL Sources

### Recommended Sources

1. **Distributor Directories**
   - ThomasNet (https://www.thomasnet.com)
   - Kompass (https://www.kompass.com)
   - Alibaba (https://www.alibaba.com)

2. **Industry Sites**
   - BevNET (https://www.bevnet.com)
   - Beverage Industry (https://www.beverageindustry.com)

3. **Regional Research**
   - Google Maps (HORECA in Northern CA)
   - Yelp (Restaurants, cafes)
   - LinkedIn (Company searches)

4. **Trade Associations**
   - National Grocers Association
   - Food Marketing Institute
   - Specialty Food Association

5. **Trade Shows**
   - Natural Products Expo West
   - Fancy Food Show
   - IFT Food Expo

## 🔍 Data Quality

### Quality Metrics

- **Data Quality Score**: Percentage of required fields filled
- **Fit Score**: Alignment with Babi's target criteria
- **Completeness**: Contact info, business details, certifications

### Quality Thresholds

- **High Quality**: Data quality ≥ 80%
- **Medium Quality**: Data quality 50-79%
- **Low Quality**: Data quality < 50%

## 🛠️ Customization

### Adding New Scoring Criteria

Edit `databricks_schema.py`:

```python
LEAD_SCORING_CRITERIA = {
    "NEW_SEGMENT": {
        "criterion_1": 30,
        "criterion_2": 25,
        # Add more criteria
    }
}
```

### Adding New Target Websites

Edit `target_urls_config.py`:

```python
NEW_CATEGORY = [
    "https://www.new-target-1.com",
    "https://www.new-target-2.com",
]
```

### Custom Extraction Logic

Edit `databricks_scraper.py`:

```python
def extract_custom_field(self, soup, text):
    # Add custom extraction logic
    pass
```

## 📞 Support & Maintenance

### Regular Maintenance Tasks

1. **Weekly**: Review scraping success rates
2. **Monthly**: Update target URL lists
3. **Quarterly**: Refine scoring criteria
4. **Annually**: Review and update schemas

### Troubleshooting

**Issue**: Low scraping success rate
- **Solution**: Check website structure changes, update parsers

**Issue**: Low data quality scores
- **Solution**: Enhance extraction logic for specific sites

**Issue**: Cluster timeout
- **Solution**: Increase cluster size or reduce URL batch size

## 📄 License

Internal use only - Babi Sales Intelligence System

## 🤝 Contributing

For questions or improvements, contact the data team.

---

**Last Updated**: October 2025
**Version**: 1.0.0
