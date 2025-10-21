# Babi Sales Intelligence Scraper - Quick Start Guide

## 🚀 Get Started in 5 Steps

### Step 1: Upload Files to Databricks

1. Log in to your Databricks workspace
2. Navigate to **Data** > **DBFS**
3. Create folder: `/FileStore/babi_scraper/`
4. Upload these files:
   - `databricks_schema.py`
   - `databricks_scraper.py`
   - `target_urls_config.py`

**Alternative (using Databricks CLI):**
```bash
databricks fs cp databricks_schema.py dbfs:/FileStore/babi_scraper/
databricks fs cp databricks_scraper.py dbfs:/FileStore/babi_scraper/
databricks fs cp target_urls_config.py dbfs:/FileStore/babi_scraper/
```

### Step 2: Create Cluster

1. Go to **Compute** > **Create Cluster**
2. Configure:
   - **Name**: `babi-scraper-cluster`
   - **Runtime**: `13.3 LTS` or higher
   - **Node Type**: `Standard_DS3_v2`
   - **Workers**: `2` (min) to `4` (max)
   - **Autoscaling**: Enabled
3. Click **Create Cluster**

### Step 3: Install Libraries

1. Select your cluster
2. Go to **Libraries** tab
3. Click **Install New**
4. Select **PyPI**
5. Install these packages:
   - `beautifulsoup4`
   - `requests`
   - `lxml`
6. Click **Install**

### Step 4: Create Notebook

1. Go to **Workspace** > **Create** > **Notebook**
2. Name: `Babi Sales Intelligence Scraper`
3. Language: **Python**
4. Cluster: Select your cluster
5. Copy content from `babi_scraper_notebook.py`
6. Paste into notebook

### Step 5: Run Your First Scrape

1. **Update target URLs** in the notebook (Cell #2):
   ```python
   target_urls = [
       "https://www.unitednaturalfoods.com",  # UNFI
       "https://www.kehefoods.com",  # KeHE
       "https://www.raleys.com",  # Raley's (Sacramento)
   ]
   ```

2. **Run all cells** sequentially (Shift + Enter)

3. **View results** in the output tables

4. **Export high-priority leads**:
   ```python
   high_priority.write.csv("/dbfs/babi_sales/leads.csv", header=True)
   ```

## 📊 Expected Output

After running the scraper, you'll get:

### Delta Tables
- `babi_sales_partners` - All scraped partners

### CSV Files
- `high_priority_leads.csv` - Fit score ≥ 70
- Partners with contact info, fit scores, and recommendations

### Sample Output
```
Company Name: UNFI (United Natural Foods Inc.)
Business Type: Distributor
Email: info@unfi.com
Phone: +1-xxx-xxx-xxxx
Location: Sacramento, CA
Fit Score: 85
Priority: High
Target Brand: KOH, VIVALOE
Has Competing Brands: No
```

## 🎯 Next Steps

### 1. Research More Target URLs

Use these sources to find more targets:

**Distributor Directories:**
- ThomasNet: https://www.thomasnet.com/browse/beverage-distributors/
- Kompass: https://us.kompass.com/a/beverage-distributors/

**Industry Sites:**
- BevNET: https://www.bevnet.com/buyers-guide/distributors/
- Beverage Industry: https://www.beverageindustry.com/directories

**Regional Research (Northern California):**
- Google Maps: Search "beverage distributor Sacramento"
- Yelp: Search "health food store San Francisco"
- LinkedIn: Search "beverage distributor California"

### 2. Customize Scoring Criteria

Edit `databricks_schema.py` to adjust scoring:

```python
LEAD_SCORING_CRITERIA = {
    "US_WAREHOUSE_DISTRIBUTOR": {
        "no_competing_coconut_water": 30,  # Increase importance
        "distribution_in_california": 20,  # Adjust weight
        # Add new criteria
        "has_warehouse_in_northern_ca": 15,
    }
}
```

### 3. Schedule Regular Scraping

1. Go to **Workflows** > **Create Job**
2. Select your notebook
3. Schedule: **Weekly, Monday 9:00 AM**
4. Add email notifications
5. Save and enable

### 4. Integrate with CRM

Export leads to your CRM system:

```python
# Export to CSV for import
high_priority.select(
    "company_name", "email", "phone", 
    "city", "state_province", "fit_score"
).write.csv("/dbfs/babi_sales/crm_import.csv")

# Download from DBFS
# dbfs:/babi_sales/crm_import.csv
```

## 🔍 Monitoring & Optimization

### Check Scraping Success Rate

```python
# In notebook
total_urls = len(target_urls)
successful_scrapes = scraped_df.count()
success_rate = (successful_scrapes / total_urls) * 100

print(f"Success Rate: {success_rate:.1f}%")
```

### Review Data Quality

```python
# Average data quality by business type
partners_df.groupBy("business_type") \
    .agg(avg("data_quality_score").alias("avg_quality")) \
    .show()
```

### Identify High-Value Targets

```python
# Top 10 highest-scoring partners
partners_df.orderBy(desc("fit_score")) \
    .select("company_name", "business_type", "fit_score", "email") \
    .show(10)
```

## 🛠️ Troubleshooting

### Issue: "Module not found" error
**Solution**: Make sure files are uploaded to DBFS and paths are correct
```python
# Add to notebook cell 1
import sys
sys.path.append("/dbfs/FileStore/babi_scraper/")
```

### Issue: Scraping timeout
**Solution**: Reduce batch size or increase cluster workers
```python
# Scrape in smaller batches
batch_size = 10
for i in range(0, len(target_urls), batch_size):
    batch = target_urls[i:i+batch_size]
    scraper.scrape_urls_distributed(batch)
```

### Issue: Low data quality scores
**Solution**: Add site-specific parsers for major targets
```python
# In databricks_scraper.py
def extract_unfi_specific(self, soup):
    # Custom logic for UNFI website
    pass
```

## 📞 Support

For questions or issues:
1. Check the main README: `BABI_SCRAPER_README.md`
2. Review schema documentation: `databricks_schema.py`
3. Contact data team

## 🎓 Learning Resources

### Databricks Documentation
- [Databricks Notebooks](https://docs.databricks.com/notebooks/)
- [Delta Lake Guide](https://docs.databricks.com/delta/)
- [PySpark API](https://spark.apache.org/docs/latest/api/python/)

### Web Scraping Best Practices
- Respect robots.txt
- Implement rate limiting
- Handle errors gracefully
- Verify data accuracy

---

**Ready to find Babi's next big partner? Start scraping! 🚀**
