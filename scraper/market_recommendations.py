#!/usr/bin/env python3
"""
Industry Company Search - Standalone Script
Analyzes Brand.md to generate a list of companies in the same industry/field using LLM
"""

import os
import json
import argparse
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI, AzureOpenAI

# Load environment variables
load_dotenv()

# Load prompts from JSON
def load_prompts():
    """Load all prompts from ai_extraction_prompts.json"""
    prompts_path = os.path.join(os.path.dirname(__file__), "ai_extraction_prompts.json")
    with open(prompts_path, "r", encoding="utf-8") as f:
        return json.load(f)

PROMPTS = load_prompts()
SEARCH_INDUSTRY_COMPANIES_PROMPT = PROMPTS["SEARCH_INDUSTRY_COMPANIES_PROMPT"]

# OpenAI configuration
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def call_llm(prompt, provider="openai", model=None):
    """Call OpenAI or Azure OpenAI to get JSON response"""
    if not model:
        model = DEFAULT_MODEL
    
    try:
        if provider == "azure":
            client = AzureOpenAI(
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
            )
        else:
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0
        )
        
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"  ⚠️  LLM Error: {e}")
        return None

def search_industry_companies(brand_file_path, provider="openai"):
    """
    Use LLM to analyze Brand.md and generate a list of companies in the same industry/field
    Returns a comprehensive company list with names, types, websites, and product URLs
    """
    print("\n[LLM] Analyzing Brand.md to search industry companies...")
    
    # Read brand file
    try:
        with open(brand_file_path, "r", encoding="utf-8") as f:
            brand_content = f.read()
    except FileNotFoundError:
        print(f"  ⚠️  Brand file not found: {brand_file_path}")
        return None
    
    # Build LLM prompt using template from ai_extraction_prompts.py
    prompt = SEARCH_INDUSTRY_COMPANIES_PROMPT.format(brand_content=brand_content)
    
    result = call_llm(prompt, provider=provider)
    
    if result and "companies" in result:
        companies = result["companies"]
        industry = result.get("industry", "Unknown Industry")
        search_criteria = result.get("search_criteria", {})
        
        print(f"  ✓ Industry: {industry}")
        print(f"  ✓ Identified {len(companies)} companies in the field")
        
        if search_criteria:
            print(f"\n  Search Criteria:")
            if "product_categories" in search_criteria:
                print(f"    - Product Categories: {', '.join(search_criteria['product_categories'][:3])}")
            if "target_regions" in search_criteria:
                print(f"    - Target Regions: {', '.join(search_criteria['target_regions'][:3])}")
        
        # Display top companies
        print(f"\n  Top Companies (by relevance):")
        for company in sorted(companies, key=lambda x: x.get('relevance_score', 0), reverse=True)[:10]:
            print(f"    - {company.get('name')} ({company.get('company_type')}) - Score: {company.get('relevance_score')}/10")
            print(f"      Region: {company.get('region')} | Category: {company.get('product_category')}")
            print(f"      {company.get('website')}")
        
        return result
    else:
        print("  ⚠️  Failed to get company list from LLM")
        return None

def main():
    parser = argparse.ArgumentParser(description="Generate Industry Company List for Brand")
    parser.add_argument("--brand-file", required=True, help="Path to Brand.md file")
    parser.add_argument("--outdir", default="output", help="Output directory")
    parser.add_argument("--provider", choices=["openai", "azure"], default="openai", help="LLM provider")
    args = parser.parse_args()
    
    os.makedirs(args.outdir, exist_ok=True)
    
    print("="*60)
    print("INDUSTRY COMPANY SEARCH")
    print("="*60)
    
    # Generate company list
    company_list = search_industry_companies(args.brand_file, provider=args.provider)
    
    if not company_list:
        print("\n❌ Failed to generate company list")
        return
    
    # Save company list
    company_list_file = os.path.join(args.outdir, "initial_company_list.json")
    with open(company_list_file, "w", encoding="utf-8") as f:
        json.dump(company_list, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Saved initial company list → {company_list_file}")
    
    # Export companies to CSV
    if company_list.get("companies"):
        companies_df = pd.DataFrame(company_list["companies"])
        companies_csv = os.path.join(args.outdir, "initial_company_list.csv")
        companies_df.to_csv(companies_csv, index=False, encoding="utf-8-sig")
        print(f"✓ Exported company list → {companies_csv}")
        
        # Show statistics
        company_types = companies_df["company_type"].value_counts()
        print(f"\n  Company Types:")
        for ctype, count in company_types.items():
            print(f"    - {ctype}: {count}")
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Industry: {company_list.get('industry', 'N/A')}")
    print(f"Total companies identified: {len(company_list.get('companies', []))}")
    
    if company_list.get('search_criteria'):
        criteria = company_list['search_criteria']
        if criteria.get('target_regions'):
            print(f"Target Regions: {', '.join(criteria.get('target_regions', []))}")
        if criteria.get('product_categories'):
            print(f"Product Categories: {', '.join(criteria.get('product_categories', []))}")
    
    print(f"\nAll files saved to: {args.outdir}/")
    print("\n✅ Company list generated successfully!")

if __name__ == "__main__":
    main()
