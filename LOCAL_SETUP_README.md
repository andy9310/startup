# Babi Trade Scraper - Local Setup Guide

Run the trade policy scraper on your local Windows machine without Databricks.

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Python Dependencies

```powershell
# Install required packages
pip install -r requirements_local.txt
```

### Step 2: Run the Scraper

```powershell
# Run the scraper
python run_scraper.py
```

That's it! The scraper will:
- Create a SQLite database (`babi_trade_data.db`)
- Scrape trade policy notifications
- Scrape tariff data
- Store everything locally

### Step 3: View the Data

```powershell
# Interactive data viewer
python view_data.py
```

## 📁 Files Overview

### Core Files
- **`local_trade_scraper.py`** - Main scraper (no Databricks required)
- **`run_scraper.py`** - Easy run script
- **`view_data.py`** - Interactive data viewer
- **`requirements_local.txt`** - Python dependencies

### Database
- **`babi_trade_data.db`** - SQLite database (created automatically)

### Legacy Files (Databricks)
- `trade_policy_scraper.py` - Original Databricks version
- `trade_policy_notebook.py` - Databricks notebook

## 📊 What Data Gets Scraped?

### 1. SPS/TBT Notifications
Trade policy notifications from WTO ePing:
- Food safety regulations (SPS)
- Technical barriers to trade (TBT)
- Ingredient restrictions
- Labeling requirements

**Relevant to:**
- KOH Coconut (coconut water regulations)
- VIVALOE (aloe vera regulations)
- NOYU Teas (tea beverage regulations)

### 2. Tariff Rates
Import tariff data for target countries:
- United States
- Canada
- Ireland, UK, Germany, France
- China, Hong Kong, Cambodia, Guam

**HS Codes:**
- 2009.89 - Coconut water
- 2202.99 - Aloe vera beverages
- 2202.10 - Tea-based beverages

## 🔍 Viewing Your Data

### Option 1: Interactive Viewer (Recommended)

```powershell
python view_data.py
```

Menu options:
1. View SPS/TBT Notifications
2. View Tariff Rates
3. View Scraping Log
4. Export to CSV
5. Exit

### Option 2: SQLite Browser

Download [DB Browser for SQLite](https://sqlitebrowser.org/) and open `babi_trade_data.db`

### Option 3: Python Script

```python
import sqlite3

conn = sqlite3.connect("babi_trade_data.db")
cursor = conn.cursor()

# View all notifications
cursor.execute("SELECT * FROM sps_tbt_notifications")
for row in cursor.fetchall():
    print(row)

conn.close()
```

## 📋 Database Schema

### Table: `sps_tbt_notifications`
| Column | Type | Description |
|--------|------|-------------|
| notification_id | TEXT | Unique ID |
| notification_number | TEXT | Official notification number |
| notification_type | TEXT | SPS or TBT |
| notifying_country | TEXT | Country issuing notification |
| title | TEXT | Notification title |
| description | TEXT | Full description |
| relevant_to_koh | BOOLEAN | Relevant to KOH Coconut |
| relevant_to_vivaloe | BOOLEAN | Relevant to VIVALOE |
| relevant_to_noyu | BOOLEAN | Relevant to NOYU Teas |
| affected_ingredients | TEXT | JSON list of ingredients |
| notification_date | TEXT | Date issued |
| comment_deadline | TEXT | Deadline for comments |
| status | TEXT | Active/Expired |
| scraped_at | TEXT | Timestamp |

### Table: `tariff_rates`
| Column | Type | Description |
|--------|------|-------------|
| tariff_id | TEXT | Unique ID |
| country_code | TEXT | ISO country code |
| country_name | TEXT | Country name |
| hs_code | TEXT | Harmonized System code |
| product_description | TEXT | Product description |
| tariff_rate | REAL | Tariff percentage |
| tariff_type | TEXT | MFN, Preferential, etc. |
| effective_date | TEXT | Date effective |
| scraped_at | TEXT | Timestamp |

### Table: `scraping_log`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment ID |
| source | TEXT | Data source name |
| status | TEXT | Success/Failed |
| records_scraped | INTEGER | Number of records |
| error_message | TEXT | Error details if failed |
| scraped_at | TEXT | Timestamp |

## ⚙️ Configuration

### Change Database Location

Edit `run_scraper.py`:
```python
db_path = "path/to/your/database.db"
scraper = LocalTradeScraper(db_path=db_path)
```

### Add More Data Sources

Edit `local_trade_scraper.py` and add methods like:
```python
def scrape_new_source(self):
    # Your scraping logic
    pass
```

Then call it in `run_full_scrape()`:
```python
def run_full_scrape(self):
    # Existing scrapers...
    
    # Add your new scraper
    data = self.scrape_new_source()
    self.save_to_database(data)
```

## 🔄 Scheduling Regular Scrapes

### Option 1: Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., Daily at 9:00 AM)
4. Action: Start a program
   - Program: `python`
   - Arguments: `C:\path\to\run_scraper.py`
   - Start in: `C:\path\to\startup`

### Option 2: Python Script with Schedule

Install schedule:
```powershell
pip install schedule
```

Create `scheduled_scraper.py`:
```python
import schedule
import time
from run_scraper import main

# Run every day at 9:00 AM
schedule.every().day.at("09:00").do(main)

while True:
    schedule.run_pending()
    time.sleep(60)
```

Run it:
```powershell
python scheduled_scraper.py
```

## 📤 Exporting Data

### Export to CSV

```powershell
python view_data.py
# Select option 4: Export to CSV
```

This creates:
- `notifications_export.csv`
- `tariffs_export.csv`

### Export to Excel

```python
import sqlite3
import pandas as pd

conn = sqlite3.connect("babi_trade_data.db")

# Export notifications
df_notif = pd.read_sql_query("SELECT * FROM sps_tbt_notifications", conn)
df_notif.to_excel("notifications.xlsx", index=False)

# Export tariffs
df_tariff = pd.read_sql_query("SELECT * FROM tariff_rates", conn)
df_tariff.to_excel("tariffs.xlsx", index=False)

conn.close()
```

## 🐛 Troubleshooting

### Issue: "Module not found" error

**Solution:** Install dependencies
```powershell
pip install -r requirements_local.txt
```

### Issue: Database locked

**Solution:** Close any programs accessing the database (SQLite Browser, Excel, etc.)

### Issue: No data scraped

**Solution:** The demo version uses sample data. To get real data:
1. Register for API access at data sources
2. Update scraper methods with real API calls
3. Add your API keys to environment variables

### Issue: Scraping timeout

**Solution:** Increase timeout in `local_trade_scraper.py`:
```python
def fetch_page(self, url: str, timeout: int = 60):  # Increase from 30 to 60
```

## 🔐 Security Notes

### API Keys
If you add real data sources requiring API keys:

1. **Never hardcode API keys in scripts**
2. Use environment variables:

```python
import os

API_KEY = os.getenv("TRADE_API_KEY")
```

3. Set environment variable in PowerShell:
```powershell
$env:TRADE_API_KEY = "your-api-key-here"
```

## 📚 Next Steps

### 1. Connect to Real Data Sources

The current scraper uses demo data. To get real data:

**WTO ePing API:**
- Register: https://epingalert.org/api
- Documentation: https://epingalert.org/api/docs

**World Bank WITS:**
- Access: https://wits.worldbank.org/
- API: https://wits.worldbank.org/witsapiintro.aspx

**WTO Tariff Database:**
- Access: https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm

### 2. Integrate with PostgreSQL

For production use, switch to PostgreSQL:

```powershell
pip install psycopg2-binary
```

Update connection in scraper:
```python
import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="babi_trade",
    user="your_user",
    password="your_password"
)
```

### 3. Build a Dashboard

Use the data to build a web dashboard:
- **Backend:** Flask/FastAPI
- **Frontend:** React/Vue
- **Database:** PostgreSQL
- **Visualization:** Chart.js/Plotly

## 📞 Support

For questions or issues:
1. Check this README
2. Review `local_trade_scraper.py` code
3. Check the main project README

## 📝 License

Internal use only - Babi Corporation

---

**Happy Scraping! 🚀**
