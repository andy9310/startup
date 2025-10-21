import requests
import pandas as pd
import re
import time
from concurrent.futures import ThreadPoolExecutor
from web_crawler_utils import crawl_links, extract_product_info, extract_supplier_info

START_PATHS = [
    'http://nydycompany.com/p_rs_RollerShades.html',
    'http://nydycompany.com/p_allproducts.html',
    'http://nydycompany.com/p_products.html',
    'http://nydycompany.com/index.html',
]

PRODUCT_URL_PATTERNS = [
    re.compile(r'/p_[a-z]{2,3}_.+?\.html', re.IGNORECASE),
]

SPEC_KEYS = [
    ('Material', re.compile(r'(?:Material|材質)[:：]?\s*(.+)', re.IGNORECASE)),
    ('Fabric', re.compile(r'(?:Fabric|布料)[:：]?\s*(.+)', re.IGNORECASE)),
    ('Model', re.compile(r'(?:Model|型號|Item No)[:：]?\s*(.+)', re.IGNORECASE)),
    ('Brand', re.compile(r'(?:Brand|品牌)[:：]?\s*(.+)', re.IGNORECASE)),
    ('Price', re.compile(r'(?:Price|價格)[:：]?\s*(.+)', re.IGNORECASE)),
    ('MOQ', re.compile(r'(?:MOQ|最小訂購量)[:：]?\s*(.+)', re.IGNORECASE)),
    ('Certification', re.compile(r'(?:Certification|認證)[:：]?\s*(.+)', re.IGNORECASE)),
    ('Size', re.compile(r'(?:Size|尺寸)[:：]?\s*(.+)', re.IGNORECASE)),
    ('Color', re.compile(r'(?:Color|顏色)[:：]?\s*(.+)', re.IGNORECASE)),
    # ...add more as needed
]

CATEGORY_KEYWORDS = [
    'roller', 'zebra', 'roman', 'venetian', 'honeycomb', 'pleated', 'vertical', 'panel', 'outdoor',
]

DELAY_SECONDS = 2
MAX_WORKERS = 2

BASE_URL = 'http://nydycompany.com/'

EXTRA_INDEX_KEYWORDS = ['product', 'all', 'index']

def main():
    all_product_urls = set()
    for start in START_PATHS:
        found = crawl_links(
            start_url=start,
            base_url=BASE_URL,
            product_patterns=PRODUCT_URL_PATTERNS,
            supplier_patterns=None,
            delay_seconds=DELAY_SECONDS,
            extra_index_keywords=EXTRA_INDEX_KEYWORDS
        )[0]
        all_product_urls.update(found)
    print(f"共發現產品頁: {len(all_product_urls)}")
    results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = [ex.submit(requests.get, url, timeout=10) for url in all_product_urls]
        for fut, url in zip(futs, all_product_urls):
            try:
                resp = fut.result()
                resp.encoding = resp.apparent_encoding
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(resp.text, 'html.parser')
                info = extract_product_info(soup, url, CATEGORY_KEYWORDS, SPEC_KEYS)
                results.append(info)
                print(f"[OK] {info['name']} ({info['category']})")
            except Exception as e:
                print(f"[ERR] {url}: {e}")
            time.sleep(DELAY_SECONDS)
    df = pd.DataFrame(results)
    df.to_csv('nydy_all_products.csv', index=False, encoding='utf-8-sig')
    print('所有產品資訊已輸出到 nydy_all_products.csv')

if __name__ == '__main__':
    main() 