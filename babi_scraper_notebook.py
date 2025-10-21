# Databricks notebook source
# MAGIC %md
# MAGIC # Babi Sales Intelligence Web Scraper
# MAGIC 
# MAGIC This notebook scrapes potential business partners for Babi's beverage brands:
# MAGIC - **KOH Coconut**: 100% coconut water from Thailand
# MAGIC - **VIVALOE**: Aloe Vera drinks with real Aloe Vera
# MAGIC - **NOYU Teas**: Functional teas and bubble tea
# MAGIC 
# MAGIC **Target Markets**: North America (US, Canada), Europe
# MAGIC 
# MAGIC **Target Partners**:
# MAGIC - Distributors/Wholesalers (no competing coconut water/aloe vera brands)
# MAGIC - Retailers & Grocery Stores (direct sales from Sacramento warehouse)
# MAGIC - HORECA (Hotels, Restaurants, Food Service in Northern California)
# MAGIC - Importers (international markets, container capacity)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Setup and Configuration

# COMMAND ----------

# Install required libraries (run once per cluster)
# %pip install beautifulsoup4 requests lxml

# COMMAND ----------

# Import libraries
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import json
from datetime import datetime

# Import custom modules (upload to DBFS first)
# %run ./databricks_scraper
# %run ./databricks_schema

# COMMAND ----------

# Configuration
OUTPUT_PATH = "/dbfs/babi_sales_intelligence/"
DELTA_PATH = "/mnt/delta/babi_sales/"
SCRAPER_VERSION = "1.0.0"

# Create output directories
dbutils.fs.mkdirs(OUTPUT_PATH)
dbutils.fs.mkdirs(DELTA_PATH)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Define Target URLs

# COMMAND ----------

# Target URLs for scraping
# These should be researched and compiled based on:
# - Beverage distributor directories
# - Industry associations
# - Competitor analysis
# - Geographic targeting (Northern California, US, Canada, Europe)

target_urls = [
    # Example Distributors (Replace with actual URLs)
    "https://www.example-beverage-distributor.com",
    "https://www.example-health-food-wholesaler.com",
    
    # Example Retailers
    "https://www.example-natural-grocery.com",
    "https://www.example-convenience-store.com",
    
    # Example HORECA
    "https://www.example-hotel-group.com",
    "https://www.example-restaurant-chain.com",
    
    # Example International Importers
    "https://www.example-canadian-importer.com",
    "https://www.example-european-distributor.com",
]

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Initialize Scraper

# COMMAND ----------

# Import scraper class
from databricks_scraper import BabiSalesIntelligenceScraper

# Initialize scraper
scraper = BabiSalesIntelligenceScraper(
    spark=spark,
    output_path=OUTPUT_PATH
)

print(f"Scraper initialized. Version: {scraper.scraper_version}")
print(f"Output path: {OUTPUT_PATH}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Run Distributed Scraping

# COMMAND ----------

# Create DataFrame from target URLs
urls_df = spark.createDataFrame(
    [(url,) for url in target_urls], 
    ["url"]
)

print(f"Total URLs to scrape: {urls_df.count()}")
display(urls_df)

# COMMAND ----------

# Scrape URLs in parallel
# This will distribute the scraping across cluster workers

from pyspark.sql.functions import udf
from pyspark.sql.types import StringType

def scrape_partner_udf(url):
    """UDF to scrape a single partner URL."""
    try:
        result = scraper.scrape_partner_page(url)
        return json.dumps(result) if result else None
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None

# Register UDF
scrape_udf = udf(scrape_partner_udf, StringType())

# Apply scraping
scraped_df = urls_df.withColumn("scraped_data", scrape_udf(col("url")))

# Filter successful scrapes
scraped_df = scraped_df.filter(col("scraped_data").isNotNull())

print(f"Successfully scraped: {scraped_df.count()} URLs")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Parse and Structure Data

# COMMAND ----------

from databricks_schema import PARTNER_SCHEMA

# Parse JSON data into structured format
from pyspark.sql.functions import from_json

partners_df = scraped_df.select(
    col("url"),
    from_json(col("scraped_data"), PARTNER_SCHEMA).alias("partner")
).select("partner.*")

# Display results
display(partners_df)

# COMMAND ----------

# Show summary statistics
print("=== Scraping Summary ===")
print(f"Total partners scraped: {partners_df.count()}")
print(f"\nBusiness Type Distribution:")
partners_df.groupBy("business_type").count().orderBy(desc("count")).show()

print(f"\nPriority Level Distribution:")
partners_df.groupBy("priority_level").count().orderBy(desc("count")).show()

print(f"\nTarget Brand Distribution:")
partners_df.groupBy("target_brand").count().orderBy(desc("count")).show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Save to Delta Lake

# COMMAND ----------

# Save to Delta table
delta_table_path = f"{DELTA_PATH}/partners"

partners_df.write \
    .format("delta") \
    .mode("append") \
    .option("mergeSchema", "true") \
    .save(delta_table_path)

# Register as table
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS babi_sales_partners
    USING DELTA
    LOCATION '{delta_table_path}'
""")

print(f"Data saved to Delta table: babi_sales_partners")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Data Quality Analysis

# COMMAND ----------

# Analyze data quality
quality_df = partners_df.select(
    "partner_id",
    "company_name",
    "business_type",
    "data_quality_score",
    "fit_score",
    "priority_level"
).orderBy(desc("fit_score"))

display(quality_df)

# COMMAND ----------

# High priority leads (fit score >= 70)
high_priority = partners_df.filter(col("fit_score") >= 70)

print(f"High Priority Leads: {high_priority.count()}")
display(high_priority.select(
    "company_name",
    "business_type",
    "email",
    "phone",
    "city",
    "state_province",
    "target_brand",
    "fit_score",
    "has_competing_brands"
))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Export Results

# COMMAND ----------

# Export high priority leads to CSV
high_priority_csv_path = f"{OUTPUT_PATH}/high_priority_leads.csv"

high_priority.select(
    "company_name",
    "business_type",
    "email",
    "phone",
    "address",
    "city",
    "state_province",
    "country",
    "website_url",
    "target_brand",
    "market_segment",
    "fit_score",
    "has_competing_brands",
    "product_categories",
    "certifications"
).coalesce(1) \
 .write \
 .mode("overwrite") \
 .option("header", "true") \
 .csv(high_priority_csv_path)

print(f"High priority leads exported to: {high_priority_csv_path}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 9. Visualization

# COMMAND ----------

# Visualize fit score distribution
display(
    partners_df.select("fit_score", "priority_level")
    .groupBy("priority_level")
    .agg(
        count("*").alias("count"),
        avg("fit_score").alias("avg_fit_score"),
        max("fit_score").alias("max_fit_score")
    )
)

# COMMAND ----------

# Geographic distribution
display(
    partners_df.groupBy("country", "state_province")
    .count()
    .orderBy(desc("count"))
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10. Schedule as Job
# MAGIC 
# MAGIC To run this notebook as a scheduled job:
# MAGIC 1. Go to Workflows > Create Job
# MAGIC 2. Select this notebook
# MAGIC 3. Configure cluster
# MAGIC 4. Set schedule (e.g., weekly)
# MAGIC 5. Add email notifications
# MAGIC 
# MAGIC **Recommended Schedule**: Weekly on Monday mornings
# MAGIC 
# MAGIC **Cluster Configuration**:
# MAGIC - Runtime: 13.3 LTS or higher
# MAGIC - Node type: Standard_DS3_v2 or similar
# MAGIC - Workers: 2-4 (depending on URL count)
# MAGIC - Libraries: beautifulsoup4, requests, lxml

# COMMAND ----------

# MAGIC %md
# MAGIC ## Next Steps
# MAGIC 
# MAGIC 1. **Research and compile target URLs** from:
# MAGIC    - Beverage distributor directories (ThomasNet, Kompass)
# MAGIC    - Industry associations (National Grocers Association, FMI)
# MAGIC    - Google Maps / Yelp for HORECA in Northern California
# MAGIC    - LinkedIn company searches
# MAGIC    - Trade show exhibitor lists
# MAGIC 
# MAGIC 2. **Enhance scraping logic** for specific websites:
# MAGIC    - Add site-specific parsers for major directories
# MAGIC    - Implement pagination handling
# MAGIC    - Add retry logic and rate limiting
# MAGIC 
# MAGIC 3. **Integrate with CRM**:
# MAGIC    - Export to Salesforce, HubSpot, or other CRM
# MAGIC    - Set up automated lead assignment
# MAGIC 
# MAGIC 4. **Add monitoring**:
# MAGIC    - Track scraping success rates
# MAGIC    - Monitor data quality trends
# MAGIC    - Alert on high-priority leads
