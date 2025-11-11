# Intermediate AI Extraction Files - Implementation Summary

## ✅ What Was Added

### New Output Files Created

1. **`ai_extracted_structured_data.json`** - Own Products
2. **`company_ai_extracted_structured_data.json`** - Company Products

Both files save **intermediate LLM extraction results** with metadata before final processing.

---

## File Structure

### 1. `ai_extracted_structured_data.json`

**Location**: `output/ai_extracted_structured_data.json`

**Created by**: Pipeline 1 (Own Products scraping)

**Structure**:
```json
{
  "extraction_timestamp": "2024-11-11T02:00:00Z",
  "extraction_source": "LLM-based product extraction from website crawl",
  "total_products_extracted": 45,
  "total_nutrition_records": 12,
  "products": [
    {
      "brand": "KOH Coconut",
      "name": "Pure Coconut Water",
      "ingredients": "100% Coconut Water",
      "website": "https://kohcoconut.com",
      "target_countries": ["United States", "Canada"]
    }
  ],
  "nutrition_data": {
    "KOH Coconut_https://kohcoconut.com": {
      "product_url": "...",
      "nutrition_facts": {...}
    }
  }
}
```

### 2. `company_ai_extracted_structured_data.json`

**Location**: `output/company_ai_extracted_structured_data.json`

**Created by**: Pipeline 2, Phase 2 (Company website scraping)

**Structure**:
```json
{
  "extraction_timestamp": "2024-11-11T02:00:00Z",
  "extraction_source": "LLM-based product extraction from company websites",
  "total_companies_scraped": 15,
  "total_products_extracted": 120,
  "company_products": [
    {
      "company_name": "Vita Coco",
      "company_type": "brand",
      "region": "Global",
      "product_name": "Original Coconut Water",
      "product_description": "...",
      "price": "$2.99",
      "relevance_score": 10
    }
  ]
}
```

---

## Code Changes

### Modified: `main.py`

#### 1. Own Products Extraction (Line 1999-2011)

**Added checkpoint saving after LLM extraction**:

```python
# Save intermediate AI extraction data (structured LLM output)
ai_extraction_file = os.path.join(args.outdir, "ai_extracted_structured_data.json")
ai_extraction_data = {
    "extraction_timestamp": datetime.now(timezone.utc).isoformat(),
    "extraction_source": "LLM-based product extraction from website crawl",
    "total_products_extracted": len(products),
    "total_nutrition_records": len(nutrition_data) if nutrition_data else 0,
    "products": products,
    "nutrition_data": nutrition_data if nutrition_data else {}
}
with open(ai_extraction_file, "w", encoding="utf-8") as f:
    json.dump(ai_extraction_data, f, ensure_ascii=False, indent=2)
print(f"✓ Saved AI extraction data → {ai_extraction_file}")
```

#### 2. Company Products Extraction (Line 2063-2074)

**Added checkpoint saving for company scraping**:

```python
# Save intermediate AI extraction data for company products
company_ai_extraction_file = os.path.join(args.outdir, "company_ai_extracted_structured_data.json")
company_ai_extraction_data = {
    "extraction_timestamp": datetime.now(timezone.utc).isoformat(),
    "extraction_source": "LLM-based product extraction from company websites",
    "total_companies_scraped": len(set([p.get("company_name") for p in company_products if p.get("company_name")])),
    "total_products_extracted": len(company_products),
    "company_products": company_products
}
with open(company_ai_extraction_file, "w", encoding="utf-8") as f:
    json.dump(company_ai_extraction_data, f, ensure_ascii=False, indent=2)
print(f"✓ Saved company AI extraction data → {company_ai_extraction_file}")
```

---

## Console Output

When running the scraper, you'll now see:

### Pipeline 1 Output
```
PHASE 1: SCRAPING PRODUCT WEBSITES
...
✓ Saved 45 products → output/products.json
✓ Saved AI extraction data → output/ai_extracted_structured_data.json  ⭐ NEW!
✓ Saved nutrition data → output/nutrition_data.json
✓ Saved 15 raw pages → output/crawled_site_content_raw.json
✓ Exported to CSV → output/products.csv
```

### Pipeline 2 Output
```
PHASE 1B: SCRAPING COMPANY WEBSITES
...
✓ Saved 120 company products → output/company_products.json
✓ Saved company AI extraction data → output/company_ai_extracted_structured_data.json  ⭐ NEW!
✓ Exported company products → output/company_products.csv
✓ Saved 45 raw pages → output/company_products_raw_content.json
```

---

## Benefits

### 1. Debugging
- **Inspect extraction results** without re-scraping websites
- **Compare LLM output** vs. final processed data
- **Track extraction quality** over time

### 2. Re-processing
- **Load checkpoint data** and transform without re-running LLM
- **Test different data formats** for your database
- **Re-aggregate data** with different logic

### 3. Quality Assurance
- **Timestamp tracking** - Know when data was extracted
- **Statistics** - See counts of products/companies extracted
- **Source tracking** - Know which process created the data

### 4. Development
- **A/B test prompts** - Compare extraction with different prompts
- **Tune extraction logic** - Iterate on data transformation
- **Validate extraction** - Ensure LLM extracted correctly

---

## Complete File Tree

After running the scraper, you'll have:

```
output/
├── Phase 1: Own Products
│   ├── products.json                          ← Final output
│   ├── ai_extracted_structured_data.json      ← NEW! Checkpoint
│   ├── nutrition_data.json                    
│   ├── products.csv                           
│   └── crawled_site_content_raw.json         
│
├── Phase 2: Company Intelligence
│   ├── initial_company_list.json              
│   ├── initial_company_list.csv               
│   ├── company_products.json                  ← Final output
│   ├── company_ai_extracted_structured_data.json  ← NEW! Checkpoint
│   ├── company_products.csv                   
│   └── company_products_raw_content.json     
│
├── Phase 2: Policy & Tariffs
│   ├── policy_data.json                       
│   ├── policy_notifications.csv               
│   └── tariffs.csv                            
│
└── Final Deliverables
    ├── company_profiles.json                  
    ├── trade_policy_report.json               
    └── product_tariff_report.json             
```

---

## Usage Examples

### Load and Inspect Extraction Data

```python
import json

# Load own products extraction checkpoint
with open("output/ai_extracted_structured_data.json", "r") as f:
    data = json.load(f)

print(f"Extracted at: {data['extraction_timestamp']}")
print(f"Total products: {data['total_products_extracted']}")
print(f"First product: {data['products'][0]}")

# Load company extraction checkpoint
with open("output/company_ai_extracted_structured_data.json", "r") as f:
    company_data = json.load(f)

print(f"Companies scraped: {company_data['total_companies_scraped']}")
print(f"Products extracted: {company_data['total_products_extracted']}")
```

### Compare Extraction Over Time

```python
import json
from datetime import datetime

# Load current extraction
with open("output/ai_extracted_structured_data.json", "r") as f:
    current = json.load(f)

# Load previous extraction (from backup)
with open("backup/ai_extracted_structured_data.json", "r") as f:
    previous = json.load(f)

# Compare
current_count = current['total_products_extracted']
previous_count = previous['total_products_extracted']

print(f"Product count change: {current_count - previous_count}")
print(f"Current extraction: {current['extraction_timestamp']}")
print(f"Previous extraction: {previous['extraction_timestamp']}")
```

---

## Summary

✅ **Added 2 new intermediate checkpoint files**  
✅ **Includes metadata** (timestamp, counts, source)  
✅ **Enables debugging** without re-scraping  
✅ **Allows re-processing** without re-running LLM  
✅ **Tracks extraction quality** over time  

**Status**: Ready to use! Run the scraper and the files will be created automatically. 🚀
