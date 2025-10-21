import re
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 通用爬蟲工具模組

def is_url_by_patterns(url, patterns):
    for pat in patterns:
        if pat.search(url):
            return True
    return False

def extract_category(text, category_keywords):
    text = text.lower()
    for kw in category_keywords:
        if kw in text:
            return kw
    return ''

def extract_specs(soup, spec_keys):
    specs = {}
    for row in soup.find_all('tr'):
        txt = ''.join(row.stripped_strings)
        for key, pat in spec_keys:
            m = pat.search(txt)
            if m:
                specs[key] = m.group(1)
    for p in soup.find_all(['p', 'li', 'div']):
        txt = ''.join(p.stripped_strings)
        for key, pat in spec_keys:
            m = pat.search(txt)
            if m and key not in specs:
                specs[key] = m.group(1)
    return specs

def extract_product_info(soup, url, category_keywords, spec_keys=None):
    title = soup.find(['h1', 'h2', 'h3'])
    name = title.get_text(strip=True) if title else ''
    desc = ''
    desc_tag = soup.find('meta', {'name': 'description'})
    if desc_tag:
        desc = desc_tag.get('content', '')
    else:
        ps = soup.find_all('p')
        if ps:
            desc = ' '.join([p.get_text(strip=True) for p in ps[:2]])
    category = extract_category(url + ' ' + name + ' ' + desc, category_keywords)
    supplier = ''
    for tag in soup.find_all(['a', 'span', 'div']):
        txt = tag.get_text(strip=True)
        if any(kw in txt.lower() for kw in ['supplier', '供應商', 'manufacturer', '廠商', 'factory', 'exporter', 'distributor']):
            supplier = txt
            break
    specs = extract_specs(soup, spec_keys) if spec_keys else {}
    # Extract main image URL
    image_url = ''
    img_tag = soup.find('img', {'src': True})
    if img_tag:
        image_url = img_tag['src']
    # Try to find a better image if possible
    og_img = soup.find('meta', {'property': 'og:image'})
    if og_img and og_img.get('content'):
        image_url = og_img['content']
    # Extract contact info (email, phone, address)
    contact_email = ''
    contact_phone = ''
    contact_address = ''
    text = soup.get_text(' ', strip=True)
    email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    if email_match:
        contact_email = email_match.group(0)
    phone_match = re.search(r'(\+?\d[\d\-\s]{7,}\d)', text)
    if phone_match:
        contact_phone = phone_match.group(0)
    # Try to find address by looking for keywords
    address_keywords = ['address', '地址', 'add:', '公司地址']
    for kw in address_keywords:
        idx = text.lower().find(kw)
        if idx != -1:
            contact_address = text[idx:idx+80]  # crude slice
            break
    return {
        'url': url,
        'name': name,
        'category': category,
        'desc': desc,
        'supplier': supplier,
        'image_url': image_url,
        'contact_email': contact_email,
        'contact_phone': contact_phone,
        'contact_address': contact_address,
        **specs
    }

# Optional: Add a new function for supplier/company info extraction

def extract_supplier_info(soup, url):
    # Try to extract company name, contact, email, phone, address, certifications, main products, business type, website, years, export markets
    company_name = ''
    contact_person = ''
    email = ''
    phone = ''
    address = ''
    certifications = ''
    main_products = ''
    business_type = ''
    website = ''
    years = ''
    export_markets = ''
    text = soup.get_text(' ', strip=True)
    # Company name
    h1 = soup.find('h1')
    if h1:
        company_name = h1.get_text(strip=True)
    # Contact person
    for label in ['Contact', '聯絡人', '联系人']:
        idx = text.lower().find(label.lower())
        if idx != -1:
            contact_person = text[idx:idx+40]
            break
    # Email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    if email_match:
        email = email_match.group(0)
    # Phone
    phone_match = re.search(r'(\+?\d[\d\-\s]{7,}\d)', text)
    if phone_match:
        phone = phone_match.group(0)
    # Address
    for kw in ['address', '地址', 'add:', '公司地址']:
        idx = text.lower().find(kw)
        if idx != -1:
            address = text[idx:idx+80]
            break
    # Certifications
    for kw in ['certification', '認證', 'certified']:
        idx = text.lower().find(kw)
        if idx != -1:
            certifications = text[idx:idx+60]
            break
    # Main products
    for kw in ['main products', '主要產品', '主营产品']:
        idx = text.lower().find(kw)
        if idx != -1:
            main_products = text[idx:idx+60]
            break
    # Business type
    for kw in ['business type', '公司類型', '企业类型']:
        idx = text.lower().find(kw)
        if idx != -1:
            business_type = text[idx:idx+40]
            break
    # Website
    a = soup.find('a', href=True)
    if a and ('http' in a['href']):
        website = a['href']
    # Years/Experience
    for kw in ['years', '成立', 'established']:
        idx = text.lower().find(kw)
        if idx != -1:
            years = text[idx:idx+40]
            break
    # Export markets
    for kw in ['export', '出口', 'markets']:
        idx = text.lower().find(kw)
        if idx != -1:
            export_markets = text[idx:idx+60]
            break
    return {
        'url': url,
        'company_name': company_name,
        'contact_person': contact_person,
        'email': email,
        'phone': phone,
        'address': address,
        'certifications': certifications,
        'main_products': main_products,
        'business_type': business_type,
        'website': website,
        'years': years,
        'export_markets': export_markets,
    }

def crawl_links(start_url, base_url, product_patterns, supplier_patterns=None, delay_seconds=2, extra_index_keywords=None):
    visited = set()
    to_visit = [start_url]
    found_products = set()
    found_suppliers = set()
    while to_visit:
        url = to_visit.pop()
        if url in visited:
            continue
        visited.add(url)
        try:
            resp = requests.get(url, timeout=10)
            resp.encoding = resp.apparent_encoding
            soup = BeautifulSoup(resp.text, 'html.parser')
            for a in soup.find_all('a', href=True):
                link = urljoin(url, a['href'])
                if is_url_by_patterns(link, product_patterns):
                    found_products.add(link)
                if supplier_patterns and is_url_by_patterns(link, supplier_patterns):
                    found_suppliers.add(link)
                # 遞迴發現更多索引頁
                elif (base_url in link) and (link not in visited):
                    if extra_index_keywords:
                        if any(x in a['href'].lower() for x in extra_index_keywords):
                            to_visit.append(link)
                    else:
                        to_visit.append(link)
            time.sleep(delay_seconds)
        except Exception as e:
            print(f"[ERR] crawl {url}: {e}")
    return list(found_products), list(found_suppliers) 