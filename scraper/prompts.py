"""
LLM Prompts for BABI Product Intelligence Scraper
Store all prompt templates here for easy management and version control
"""

EXTRACT_PRODUCT_CONFIG_PROMPT = """You are a data extraction assistant. Analyze the following brand information document and extract structured product configuration.

BRAND DOCUMENT:
{brand_content}

Your task:
1. Identify all product brands mentioned
2. Extract official website URLs for each brand
3. Extract target countries/markets for each brand (both currently sold and expansion targets)
4. Extract a brief product description

Return ONLY valid JSON with this exact structure:
{{
  "products": {{
    "Brand Name": {{
      "websites": ["https://example.com", ...],
      "target_countries": ["United States", "Canada", ...],
      "description": "Brief product description"
    }}
  }}
}}

Important:
- Use full country names ("United States" not "USA", "United Kingdom" not "UK")
- Include ALL websites mentioned for each brand
- Include both current markets AND expansion targets in target_countries
- Extract exact URLs from the document
"""

EXTRACT_INGREDIENTS_PROMPT = """You are a food product data extraction expert. Extract the ingredient list from the following product page content.

PRODUCT NAME: {product_name}

PAGE CONTENT:
{page_content}

Your task:
1. Find the ingredient list or composition
2. Extract the complete ingredient text
3. If ingredients are listed as percentages or amounts, include them
4. If no ingredients found, return null

Return ONLY valid JSON with this exact structure:
{{
  "ingredients": "Complete ingredient text here" or null,
  "confidence": "high" or "medium" or "low",
  "notes": "Any relevant notes about the ingredients or extraction"
}}

Examples:
- "100% Pure Coconut Water" → {{"ingredients": "100% Pure Coconut Water", "confidence": "high"}}
- "Coconut water (95%), Natural flavoring (5%)" → {{"ingredients": "Coconut water (95%), Natural flavoring (5%)", "confidence": "high"}}
- No ingredients visible → {{"ingredients": null, "confidence": "low", "notes": "No ingredient information found"}}

Important:
- Be conservative: only extract if you're confident it's the ingredient list
- Don't invent or assume ingredients
- Include preservatives, additives, and all listed components
- If you see "One ingredient:" or similar, extract what follows
"""

DETERMINE_HS_CODES_PROMPT = """You are an international trade expert specializing in HS (Harmonized System) codes for food and beverage products.

Analyze the following products and determine the appropriate HS codes for tariff lookup.

PRODUCTS:
{products_json}

Your task:
1. Analyze each product's name, ingredients, and type
2. Determine the most appropriate 6-digit HS code
3. Categorize products by their primary classification
4. Group similar products under the same HS code

Return ONLY valid JSON with this exact structure:
{{
  "hs_codes": {{
    "category_name": {{
      "hs_code": "0000.00",
      "description": "Brief description of what this code covers",
      "products": ["Product Name 1", "Product Name 2", ...]
    }}
  }}
}}

Common HS codes for reference:
- 2009.89: Coconut water (not concentrated)
- 2202.10: Waters with added sugar or sweetener
- 2202.99: Other non-alcoholic beverages (aloe, functional drinks)
- 0801.11: Fresh coconuts
- 2009.11: Orange juice
- 2106.90: Food preparations (tea mixes, functional beverages)

Examples:
Input: "100% Coconut Water", "Coconut Water with Mango"
Output:
{{
  "hs_codes": {{
    "coconut_water": {{
      "hs_code": "2009.89",
      "description": "Coconut water and coconut-based beverages",
      "products": ["100% Coconut Water", "Coconut Water with Mango"]
    }}
  }}
}}

Important:
- Use 6-digit HS codes (format: 0000.00)
- Group similar products together
- Be specific about what each code covers
- List all products that match each HS code
"""

EXTRACT_PRODUCTS_FROM_LISTING_PROMPT = """You are a product data extraction expert. Extract all products from this product listing page.

BRAND: {brand_name}
PAGE URL: {page_url}

PAGE CONTENT:
{page_content}

Your task:
1. Identify all individual products on this page
2. Extract product name, description, size/volume, and any ingredient information
3. Ignore navigation links, headers, and footer content
4. For each product, extract:
   - Product name (the actual product/flavor name, NOT the size)
   - Description (what makes this product unique)
   - Volume/Size (e.g., "500ml", "1.5L")
   - Ingredients (if mentioned)

Return ONLY valid JSON with this exact structure:
{{
  "products": [
    {{
      "name": "Product Name or Flavor",
      "description": "Product description text",
      "volume": "500ml" or "1L" or null,
      "ingredients": "ingredient list" or null
    }}
  ]
}}

Examples:
Input page with text like:
"Peach
Intense and a bit tangy.
A winning combination with Aloe juice and pulp.
Size: 500ml PET, 1.5L PET"

Output:
{{
  "products": [
    {{
      "name": "Peach",
      "description": "Intense and a bit tangy. A winning combination with Aloe juice and pulp.",
      "volume": "500ml, 1.5L",
      "ingredients": "Aloe juice, Aloe pulp, Peach"
    }}
  ]
}}

Important:
- Extract the FLAVOR/VARIANT name, not the size
- Don't include section headers like "Products" or "Conventional line"
- Focus on actual products consumers can buy
- If multiple sizes, note all of them
- Be conservative - only extract clear products
"""
