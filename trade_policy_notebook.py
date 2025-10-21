# Databricks notebook source
# MAGIC %md
# MAGIC # Babi Trade Policy & Tariff Scraper
# MAGIC 
# MAGIC This notebook scrapes regulatory and tariff data for Babi's beverage products:
# MAGIC - **KOH Coconut**: Coconut water (HS Code: 2009.89)
# MAGIC - **VIVALOE**: Aloe Vera drinks (HS Code: 2202.99)
# MAGIC - **NOYU Teas**: Tea beverages (HS Code: 2202.10)
# MAGIC 
# MAGIC ## Data Sources:
# MAGIC 1. **WTO ePing** - SPS & TBT notifications (food safety, technical barriers)
# MAGIC 2. **USA Trade Online** - U.S. tariff rates and import statistics
# MAGIC 3. **World Bank WITS** - Global tariff and non-tariff measures
# MAGIC 4. **WTO Tariff Data** - Official tariff schedules
# MAGIC 
# MAGIC ## Focus:
# MAGIC - Ingredient restrictions (coconut water, aloe vera, tea)
# MAGIC - Import tariffs by country
# MAGIC - Food safety regulations (SPS)
# MAGIC - Technical barriers to trade (TBT)
# MAGIC - Labeling and packaging requirements

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Setup

# COMMAND ----------

# Install required libraries
# %pip install beautifulsoup4 requests lxml

# COMMAND ----------

# Import libraries
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import json
from datetime import datetime

# COMMAND ----------

# Configuration
OUTPUT_PATH = "/dbfs/babi_trade_policy/"
DELTA_PATH = "/mnt/delta/babi_trade/"

# Create directories
dbutils.fs.mkdirs(OUTPUT_PATH)
dbutils.fs.mkdirs(DELTA_PATH)

print(f"Output path: {OUTPUT_PATH}")
print(f"Delta path: {DELTA_PATH}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Import Scraper Modules

# COMMAND ----------

# Import custom modules (ensure files are uploaded to DBFS)
import sys
sys.path.append("/dbfs/FileStore/babi_scraper/")

from trade_policy_schema import (
    TRADE_POLICY_SCHEMA,
    TARIFF_RATE_SCHEMA,
    SPS_TBT_NOTIFICATION_SCHEMA,
    BABI_PRODUCT_HS_CODES,
    TARGET_COUNTRIES,
    DATA_SOURCES
)

from trade_policy_scraper import TradePolicyScraper

# COMMAND ----------

# Display product HS codes
print("=== Babi Product HS Codes ===")
for product, info in BABI_PRODUCT_HS_CODES.items():
    print(f"\n{product}:")
    print(f"  Primary HS Code: {info['primary']}")
    print(f"  Description: {info['description']}")
    print(f"  Keywords: {', '.join(info['keywords'])}")

# COMMAND ----------

# Display target countries
print("=== Target Countries ===")
for priority, countries in TARGET_COUNTRIES.items():
    print(f"\n{priority}:")
    for country in countries:
        print(f"  - {country['name']} ({country['code']})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Initialize Scraper

# COMMAND ----------

# Create scraper instance
scraper = TradePolicyScraper(
    spark=spark,
    output_path=OUTPUT_PATH
)

print(f"Scraper initialized. Version: {scraper.scraper_version}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Scrape WTO ePing (SPS & TBT Notifications)
# MAGIC 
# MAGIC This section scrapes food safety (SPS) and technical barrier (TBT) notifications
# MAGIC that may affect Babi's products.

# COMMAND ----------

# Scrape WTO ePing notifications
print("Starting WTO ePing scraping...")
eping_notifications = scraper.scrape_wto_eping(max_pages=10)

print(f"\nScraped {len(eping_notifications)} notifications")

# COMMAND ----------

# Convert to DataFrame
if eping_notifications:
    eping_df = spark.createDataFrame(eping_notifications, schema=SPS_TBT_NOTIFICATION_SCHEMA)
    
    print(f"Total notifications: {eping_df.count()}")
    
    # Show sample
    display(eping_df.select(
        "notification_number",
        "notifying_country",
        "title",
        "relevant_to_koh",
        "relevant_to_vivaloe",
        "relevant_to_noyu",
        "notification_date"
    ).limit(10))
else:
    print("No ePing notifications scraped")

# COMMAND ----------

# Save to Delta table
if eping_notifications:
    scraper.save_to_delta(
        eping_notifications, 
        "babi_sps_tbt_notifications", 
        SPS_TBT_NOTIFICATION_SCHEMA
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Scrape USA Trade Online (U.S. Tariffs)

# COMMAND ----------

# Scrape USA tariff data
print("Starting USA Trade Online scraping...")
usa_tariffs = scraper.scrape_usa_trade_online()

print(f"\nScraped {len(usa_tariffs)} USA tariff records")

# COMMAND ----------

# Convert to DataFrame
if usa_tariffs:
    usa_tariffs_df = spark.createDataFrame(usa_tariffs, schema=TARIFF_RATE_SCHEMA)
    
    display(usa_tariffs_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Scrape World Bank WITS (Global Tariffs)

# COMMAND ----------

# Define target countries for WITS scraping
target_country_codes = []

# High priority countries
for country in TARGET_COUNTRIES["HIGH_PRIORITY"]:
    target_country_codes.append(country["code"])

# Medium priority countries
for country in TARGET_COUNTRIES["MEDIUM_PRIORITY"]:
    target_country_codes.append(country["code"])

print(f"Target countries: {', '.join(target_country_codes)}")

# COMMAND ----------

# Scrape WITS data
print("Starting World Bank WITS scraping...")
wits_tariffs = scraper.scrape_world_bank_wits(countries=target_country_codes)

print(f"\nScraped {len(wits_tariffs)} WITS tariff records")

# COMMAND ----------

# Convert to DataFrame
if wits_tariffs:
    wits_tariffs_df = spark.createDataFrame(wits_tariffs, schema=TARIFF_RATE_SCHEMA)
    
    print(f"Total records: {wits_tariffs_df.count()}")
    
    # Show by country
    print("\nTariffs by Country:")
    display(wits_tariffs_df.groupBy("country_name", "product_type").count())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Scrape WTO Tariff Data

# COMMAND ----------

# Scrape WTO tariff data
print("Starting WTO Tariff Data scraping...")
wto_tariffs = scraper.scrape_wto_tariff_data(countries=target_country_codes)

print(f"\nScraped {len(wto_tariffs)} WTO tariff records")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Combine and Save All Tariff Data

# COMMAND ----------

# Combine all tariff data
all_tariffs = usa_tariffs + wits_tariffs + wto_tariffs

print(f"Total tariff records: {len(all_tariffs)}")

# COMMAND ----------

# Save to Delta table
if all_tariffs:
    scraper.save_to_delta(
        all_tariffs,
        "babi_tariff_rates",
        TARIFF_RATE_SCHEMA
    )
    
    # Create DataFrame for analysis
    tariffs_df = spark.createDataFrame(all_tariffs, schema=TARIFF_RATE_SCHEMA)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 9. Data Analysis

# COMMAND ----------

# MAGIC %md
# MAGIC ### 9.1 Tariff Analysis by Country

# COMMAND ----------

# Analyze tariffs by country and product
if all_tariffs:
    print("=== Tariff Rates by Country and Product ===")
    
    tariff_summary = tariffs_df.groupBy("country_name", "product_type") \
        .agg(
            avg("mfn_rate").alias("avg_mfn_rate"),
            max("mfn_rate").alias("max_mfn_rate"),
            count("*").alias("count")
        ) \
        .orderBy("country_name", "product_type")
    
    display(tariff_summary)

# COMMAND ----------

# MAGIC %md
# MAGIC ### 9.2 SPS/TBT Notifications by Country

# COMMAND ----------

# Analyze notifications by country
if eping_notifications:
    print("=== SPS/TBT Notifications by Country ===")
    
    notification_summary = eping_df.groupBy("notifying_country") \
        .agg(
            count("*").alias("total_notifications"),
            sum(when(col("relevant_to_koh"), 1).otherwise(0)).alias("koh_relevant"),
            sum(when(col("relevant_to_vivaloe"), 1).otherwise(0)).alias("vivaloe_relevant"),
            sum(when(col("relevant_to_noyu"), 1).otherwise(0)).alias("noyu_relevant")
        ) \
        .orderBy(desc("total_notifications"))
    
    display(notification_summary)

# COMMAND ----------

# MAGIC %md
# MAGIC ### 9.3 Ingredient Restrictions Analysis

# COMMAND ----------

# Analyze ingredient restrictions
if eping_notifications:
    print("=== Ingredient Restrictions ===")
    
    # Flatten affected ingredients
    restrictions_df = eping_df.select(
        "notifying_country",
        "title",
        explode_outer("affected_ingredients").alias("ingredient")
    ).filter(col("ingredient").isNotNull())
    
    # Count by ingredient
    ingredient_counts = restrictions_df.groupBy("ingredient") \
        .agg(count("*").alias("count")) \
        .orderBy(desc("count"))
    
    display(ingredient_counts)

# COMMAND ----------

# MAGIC %md
# MAGIC ### 9.4 High Priority Alerts

# COMMAND ----------

# Identify high priority regulatory alerts
if eping_notifications:
    print("=== High Priority Regulatory Alerts ===")
    
    # Filter for notifications with banned ingredients
    high_priority = eping_df.filter(
        (size(col("affected_ingredients")) > 0) |
        (col("relevant_to_koh") == True) |
        (col("relevant_to_vivaloe") == True) |
        (col("relevant_to_noyu") == True)
    )
    
    display(high_priority.select(
        "notification_number",
        "notifying_country",
        "title",
        "affected_ingredients",
        "relevant_to_koh",
        "relevant_to_vivaloe",
        "relevant_to_noyu",
        "comment_deadline"
    ))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10. Export Results

# COMMAND ----------

# MAGIC %md
# MAGIC ### 10.1 Export Tariff Summary

# COMMAND ----------

# Export tariff summary to CSV
if all_tariffs:
    tariff_export_path = f"{OUTPUT_PATH}/tariff_summary.csv"
    
    tariffs_df.select(
        "country_name",
        "product_type",
        "relevant_brand",
        "hs_code",
        "mfn_rate",
        "preferential_rate",
        "source"
    ).coalesce(1) \
     .write \
     .mode("overwrite") \
     .option("header", "true") \
     .csv(tariff_export_path)
    
    print(f"Tariff summary exported to: {tariff_export_path}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 10.2 Export High Priority Notifications

# COMMAND ----------

# Export high priority notifications
if eping_notifications:
    notifications_export_path = f"{OUTPUT_PATH}/high_priority_notifications.csv"
    
    high_priority.select(
        "notification_number",
        "notifying_country",
        "title",
        "description",
        "affected_ingredients",
        "relevant_to_koh",
        "relevant_to_vivaloe",
        "relevant_to_noyu",
        "comment_deadline"
    ).coalesce(1) \
     .write \
     .mode("overwrite") \
     .option("header", "true") \
     .csv(notifications_export_path)
    
    print(f"High priority notifications exported to: {notifications_export_path}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 11. Summary Report

# COMMAND ----------

print("="*80)
print("BABI TRADE POLICY SCRAPING SUMMARY")
print("="*80)

print(f"\n📊 Data Collection:")
print(f"  - SPS/TBT Notifications: {len(eping_notifications) if eping_notifications else 0}")
print(f"  - Tariff Records: {len(all_tariffs) if all_tariffs else 0}")

print(f"\n🌍 Countries Covered:")
if all_tariffs:
    countries = tariffs_df.select("country_name").distinct().collect()
    for row in countries:
        print(f"  - {row.country_name}")

print(f"\n📦 Products Analyzed:")
print(f"  - KOH Coconut (HS: {BABI_PRODUCT_HS_CODES['KOH_COCONUT']['primary']})")
print(f"  - VIVALOE (HS: {BABI_PRODUCT_HS_CODES['VIVALOE']['primary']})")
print(f"  - NOYU Teas (HS: {BABI_PRODUCT_HS_CODES['NOYU_TEAS']['primary']})")

print(f"\n💾 Data Storage:")
print(f"  - Delta Tables: babi_sps_tbt_notifications, babi_tariff_rates")
print(f"  - CSV Exports: {OUTPUT_PATH}")

print("\n" + "="*80)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 12. Next Steps
# MAGIC 
# MAGIC ### Immediate Actions:
# MAGIC 1. **Review high priority notifications** - Check for ingredient restrictions
# MAGIC 2. **Analyze tariff rates** - Identify markets with favorable tariffs
# MAGIC 3. **Compliance check** - Ensure products meet all requirements
# MAGIC 
# MAGIC ### Regular Monitoring:
# MAGIC - Schedule this notebook to run **weekly** to catch new notifications
# MAGIC - Set up alerts for high-priority regulatory changes
# MAGIC - Track comment deadlines for relevant notifications
# MAGIC 
# MAGIC ### Data Enhancement:
# MAGIC - Add more data sources (national food safety agencies)
# MAGIC - Implement detailed HS code mapping
# MAGIC - Add historical trend analysis
# MAGIC 
# MAGIC ### Integration:
# MAGIC - Connect to compliance management system
# MAGIC - Export to regulatory team dashboard
# MAGIC - Integrate with product development workflow

# COMMAND ----------

# MAGIC %md
# MAGIC ## Schedule as Job
# MAGIC 
# MAGIC To run this notebook as a scheduled job:
# MAGIC 1. Go to **Workflows** > **Create Job**
# MAGIC 2. Select this notebook
# MAGIC 3. Configure cluster (Runtime 13.3 LTS, 2 workers)
# MAGIC 4. Set schedule: **Weekly on Monday, 9:00 AM**
# MAGIC 5. Add email notifications for high-priority alerts
# MAGIC 6. Enable retry on failure
