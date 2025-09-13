import requests
from bs4 import BeautifulSoup
import time
import pandas as pd

def get_html(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status() # Raises an HTTPError for bad responses
        return response.content
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        return None

def pages_loop(target_url):
    html_content = get_html(target_url)
    if html_content is None:
        return []
    
    doc = BeautifulSoup(html_content, "html.parser")
    pagination_el = doc.find('ul', class_="pagination")
    if not pagination_el:
        print("No pagination element found. Assuming a single page.")
        return [target_url]
    
    last_page = pagination_el.find_all('a')[-2]
    try:
        last_page_number = int(last_page.text.strip())
    except (ValueError, IndexError):
        print("Could not determine the last page number.")
        return [target_url]

    url_list = [f"{target_url}&page={page_number}" for page_number in range(1, last_page_number + 1)]
    print(f"Found {last_page_number} pages to scrape.")
    return url_list

def get_product_links(url):
    html_content = get_html(url)
    if html_content is None:
        return []

    doc = BeautifulSoup(html_content, "html.parser")
    
    # Find all individual product containers
    product_containers = doc.find_all('div', class_="p-item")
    if not product_containers:
        print(f"No product containers found on {url}. Check for class 'p-item'.")
        return []

    product_links = set()
    for container in product_containers:
        # Find the product link (the <a> tag) within the p-item-name heading
        link_el = container.find('h4', class_='p-item-name').a
        if link_el and link_el.get('href'):
            product_links.add(link_el['href'])

    print(f"Found {len(product_links)} product links on page.")
    return list(product_links)


def get_product_info(doc):
    name = ""
    price = ""
    stock = ""
    product_code = ""
    brand = ""
    specification = {}

    name_el = doc.find('h1', class_="product-name")
    if name_el:
        name = name_el.text.strip()

    price_el = doc.find('td', class_="product-info-data product-price")
    if price_el:
        ins_el = price_el.ins
        if ins_el:
            price = ins_el.text.strip()
        else:
            price = price_el.text.strip()

    stock_el = doc.find('td', class_="product-info-data product-status")
    if stock_el:
        stock = stock_el.text.strip()

    product_code_el = doc.find('td', class_="product-info-data product-code")
    if product_code_el:
        product_code = product_code_el.text.strip()

    brand_el = doc.find('td', class_="product-info-data product-brand")
    if brand_el:
        brand = brand_el.text.strip()

    specificationHeader = [header.text.strip() for header in doc.find_all('td', class_="name")]
    specificationData = [data.text.strip() for data in doc.find_all('td', class_="value")]
    
    specification = dict(zip(specificationHeader, specificationData))

    return {
        "name": name,
        "price": price,
        "stock": stock,
        "product_code": product_code,
        "brand": brand,
        "specification": specification
    }

def save_to_csv(fileName, scrapped_data):
    if not scrapped_data:
        print("No data to save.")
        return

    try:
        df = pd.DataFrame(scrapped_data)
        df.to_csv(fileName, index=False)
        print(f"Successfully saved {len(scrapped_data)} products to {fileName}")
    except Exception as e:
        print(f"An error occurred while saving the CSV: {e}")

# --- Main Execution Block ---
target_url = "https://www.startech.com.bd/desktops?filter_status=7"

print("Starting the scraping process...")

category_url_list = pages_loop(target_url)

unique_product_links = set()
for url in category_url_list:
    product_links = get_product_links(url)
    unique_product_links.update(product_links)

print(f"Total unique product links found: {len(unique_product_links)}")

scrapped_data = []
for i, link in enumerate(unique_product_links):
    print(f"Scraping product {i+1}/{len(unique_product_links)}: {link}")
    html_content = get_html(link)
    if html_content is None:
        continue
    
    doc = BeautifulSoup(html_content, "html.parser")
    product_info = get_product_info(doc)
    scrapped_data.append(product_info)
    time.sleep(1) # Be a good web citizen

fileName = "product_info.csv"
save_to_csv(fileName, scrapped_data)

print("Scraping and saving process complete.")