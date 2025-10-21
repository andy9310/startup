# Babi Trade Scraper - Quick Reference

## 🚀 Running the Scraper

```powershell
# Run the scraper
python run_scraper.py
```

## 📊 View Data

```powershell
# Interactive viewer
python view_data.py
```

## 📁 Files Created

- **`babi_trade_data.db`** - SQLite database with all scraped data
- **`notifications_export.csv`** - Exported notifications (after using view_data.py)
- **`tariffs_export.csv`** - Exported tariffs (after using view_data.py)

## 📋 Database Tables

### 1. `sps_tbt_notifications`
Trade policy notifications (SPS/TBT) from WTO

**Key columns:**
- `notification_number` - Official ID (e.g., G/SPS/N/USA/3456)
- `title` - Notification title
- `notifying_country` - Country issuing the notification
- `relevant_to_koh` - Relevant to KOH Coconut
- `relevant_to_vivaloe` - Relevant to VIVALOE
- `relevant_to_noyu` - Relevant to NOYU Teas
- `affected_ingredients` - List of ingredients mentioned
- `comment_deadline` - Deadline to submit comments

### 2. `tariff_rates`
Import tariff rates by country and HS code

**Key columns:**
- `country_name` - Target country
- `hs_code` - Harmonized System code
- `product_description` - Product type
- `tariff_rate` - Tariff percentage
- `tariff_type` - MFN, Preferential, etc.

### 3. `scraping_log`
Activity log of all scraping runs

## 🔍 Quick Queries

### View all notifications for USA
```sql
SELECT * FROM sps_tbt_notifications 
WHERE country_code = 'US'
ORDER BY notification_date DESC;
```

### View tariffs for coconut water
```sql
SELECT country_name, tariff_rate, tariff_type 
FROM tariff_rates 
WHERE hs_code = '2009.89'
ORDER BY tariff_rate DESC;
```

### View notifications relevant to VIVALOE
```sql
SELECT notification_number, title, notifying_country 
FROM sps_tbt_notifications 
WHERE relevant_to_vivaloe = 1;
```

## 📤 Export Data

### Option 1: Use viewer script
```powershell
python view_data.py
# Select option 4: Export to CSV
```

### Option 2: Python script
```python
import sqlite3
import pandas as pd

conn = sqlite3.connect("babi_trade_data.db")
df = pd.read_sql_query("SELECT * FROM sps_tbt_notifications", conn)
df.to_excel("notifications.xlsx", index=False)
conn.close()
```

## ⚙️ Customization

### Change scraping frequency
Edit `run_scraper.py` or use Windows Task Scheduler

### Add new data sources
Edit `local_trade_scraper.py` and add new scraping methods

### Change database location
```python
scraper = LocalTradeScraper(db_path="path/to/your/database.db")
```

## 🐛 Common Issues

### "Module not found"
```powershell
pip install -r requirements_local.txt
```

### "Database is locked"
Close any programs accessing the database (SQLite Browser, Excel, etc.)

### No data showing
The scraper is in demo mode. To get real data:
1. Register for API access at data sources
2. Update scraper methods with real API endpoints
3. Add API keys as environment variables

## 📚 Documentation

- **Full Setup Guide:** `LOCAL_SETUP_README.md`
- **Main README:** `README.md`
- **Trade Policy Guide:** `TRADE_POLICY_README.md`

## 🎯 Products Tracked

| Product | HS Code | Keywords |
|---------|---------|----------|
| **KOH Coconut** | 2009.89 | coconut water, coconut juice |
| **VIVALOE** | 2202.99 | aloe vera, aloe drink |
| **NOYU Teas** | 2202.10 | tea beverage, iced tea, bubble tea |

## 🌍 Target Markets

**High Priority:** USA, Canada  
**Medium Priority:** Ireland, UK, Germany, France  
**Expansion:** China, Hong Kong, Cambodia, Guam

---

**Need help?** Check `LOCAL_SETUP_README.md` for detailed instructions.
