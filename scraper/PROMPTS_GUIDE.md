# LLM Prompts Guide

## Overview

All LLM prompts are now stored in `prompts.py` for easier management and version control.

## File Structure

```
scraper/
├── main.py              ← Uses prompts from prompts.py
├── prompts.py           ← All LLM prompts stored here
├── test_prompts.py      ← Test script for prompts
└── ...
```

## Current Prompts

### `EXTRACT_PRODUCT_CONFIG_PROMPT`

**Purpose**: Extract structured product configuration from Brand.md

**Input**: Brand markdown content

**Output**: JSON with:
```json
{
  "products": {
    "Brand Name": {
      "websites": ["url1", "url2"],
      "target_countries": ["Country1", "Country2"],
      "description": "Brief description"
    }
  }
}
```

**Used by**: `extract_product_config_from_brand_md()` function

## How to Customize Prompts

### 1. Edit prompts.py

```python
# prompts.py
EXTRACT_PRODUCT_CONFIG_PROMPT = """Your custom prompt here...

BRAND DOCUMENT:
{brand_content}

... rest of prompt ...
"""
```

### 2. Test Your Changes

```powershell
# Test prompt import and formatting
python test_prompts.py

# Test full extraction (requires API key)
python main.py --brand-file ../Brand.md
```

### 3. Version Control

Commit `prompts.py` separately to track prompt changes:
```bash
git add prompts.py
git commit -m "Update product extraction prompt"
```

## Benefits of Separate Prompts File

| Benefit | Description |
|---------|-------------|
| **Easy Editing** | Edit prompts without touching code |
| **Version Control** | Track prompt changes independently |
| **Reusability** | Import prompts in multiple scripts |
| **Testing** | Test prompts in isolation |
| **Documentation** | Clear separation of prompts and logic |

## Adding New Prompts

To add a new prompt for future features:

```python
# prompts.py

EXTRACT_PRODUCT_CONFIG_PROMPT = """..."""

# New prompt for analyzing ingredients
ANALYZE_INGREDIENTS_PROMPT = """You are a food safety expert...

PRODUCT DATA:
{product_data}

Your task:
1. Identify potential allergens
2. Flag regulated substances
...
"""

# New prompt for policy analysis
ANALYZE_POLICY_PROMPT = """..."""
```

Then use in your code:
```python
from prompts import ANALYZE_INGREDIENTS_PROMPT

result = call_llm(ANALYZE_INGREDIENTS_PROMPT.format(product_data=data))
```

## Prompt Template Variables

When creating prompts, use `{variable_name}` for dynamic content:

```python
EXAMPLE_PROMPT = """Process the following data:

INPUT:
{input_data}

OPTIONS:
{options}
"""

# Usage
prompt = EXAMPLE_PROMPT.format(
    input_data="...",
    options="..."
)
```

## Testing Prompts

Use `test_prompts.py` to verify prompts work:

```python
from prompts import YOUR_PROMPT

# Test import
print("✓ Import successful")

# Test formatting
formatted = YOUR_PROMPT.format(variable="test")
print(f"✓ Formatted length: {len(formatted)}")

# Preview output
print(formatted[:200])
```

## Best Practices

### 1. Clear Instructions
```python
GOOD_PROMPT = """You are a data extraction assistant.

Task: Extract product brands from the document.

Return JSON: {"brands": [...]}
"""

BAD_PROMPT = """Extract brands."""
```

### 2. Specify Output Format
```python
GOOD_PROMPT = """Return ONLY valid JSON with this exact structure:
{{
  "products": {{
    "Brand": {{"websites": [...], "countries": [...]}}
  }}
}}
"""
```

### 3. Provide Examples
```python
GOOD_PROMPT = """Extract country names.

Example:
Input: "We sell in USA and UK"
Output: ["United States", "United Kingdom"]

Important: Use full country names.
"""
```

### 4. Use Comments
```python
# This prompt extracts product configuration from brand documents
# Last updated: 2025-11-05
# Model: gpt-4o-mini
EXTRACT_PRODUCT_CONFIG_PROMPT = """..."""
```

## Troubleshooting

### Prompt Not Found
```
ImportError: cannot import name 'PROMPT_NAME' from 'prompts'
```
**Fix**: Check spelling in `prompts.py` and import statement

### Format Error
```
KeyError: 'variable_name'
```
**Fix**: Ensure all `{variables}` in prompt are provided in `.format()`

### Wrong Output Format
**Fix**: Make prompt instructions more explicit, add output examples

## Future Prompts (Planned)

```python
# prompts.py

# Phase 2 - Ingredient Analysis
EXTRACT_INGREDIENTS_PROMPT = """..."""
IDENTIFY_ALLERGENS_PROMPT = """..."""

# Phase 3 - Policy Intelligence
ANALYZE_POLICY_RELEVANCE_PROMPT = """..."""
SUMMARIZE_REGULATIONS_PROMPT = """..."""

# Phase 4 - Market Analysis
COMPARE_COMPETITORS_PROMPT = """..."""
IDENTIFY_OPPORTUNITIES_PROMPT = """..."""
```

## Example: Full Workflow

```python
# 1. Import prompts
from prompts import EXTRACT_PRODUCT_CONFIG_PROMPT

# 2. Prepare data
with open("Brand.md") as f:
    brand_content = f.read()

# 3. Format prompt
prompt = EXTRACT_PRODUCT_CONFIG_PROMPT.format(
    brand_content=brand_content
)

# 4. Call LLM
result = call_llm(prompt)

# 5. Use result
if result and "products" in result:
    products = result["products"]
    print(f"Extracted {len(products)} brands")
```

## Summary

✅ **All prompts in one place** - `prompts.py`  
✅ **Easy to edit** - No code changes needed  
✅ **Version controlled** - Track prompt evolution  
✅ **Testable** - Use `test_prompts.py`  
✅ **Reusable** - Import anywhere  

Now you can iterate on prompts quickly without touching application code! 🚀
