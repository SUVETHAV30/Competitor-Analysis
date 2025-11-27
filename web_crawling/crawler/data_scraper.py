import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from urllib.parse import urljoin

# Website URL - Change this to your target website
BASE_URL = "https://mykaoshop.com"  # Replace with your URL

def get_categories(url):
    """Extract all category URLs from the main page"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        categories = []
        seen_urls = set()
        
        # Look for category/collection links
        links = soup.find_all('a', href=lambda x: x and ('/collection' in x or '/category' in x))
        
        for link in links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            if not href or not text or href in seen_urls:
                continue
            
            full_url = urljoin(url, href)
            seen_urls.add(href)
            
            categories.append({
                'name': text,
                'url': full_url
            })
        
        return categories
    
    except Exception as e:
        print(f"Error getting categories: {e}")
        return []

def get_products_from_category(category_url, category_name):
    """Extract all products from a specific category page"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(category_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        products = []
        
        # Common selectors for products (adjust based on website)
        # Method 1: Look for product cards/items
        product_elements = soup.find_all(['div', 'article', 'li'], 
                                        class_=lambda x: x and any(term in str(x).lower() 
                                        for term in ['product', 'item', 'card']))
        
        for product in product_elements:
            # Try to find product name
            name_elem = product.find(['h2', 'h3', 'h4', 'a', 'span'], 
                                    class_=lambda x: x and any(term in str(x).lower() 
                                    for term in ['title', 'name', 'product']))
            
            # Try to find product link
            link_elem = product.find('a', href=True)
            
            # Try to find price
            price_elem = product.find(['span', 'div'], 
                                     class_=lambda x: x and 'price' in str(x).lower())
            
            if name_elem:
                product_name = name_elem.get_text(strip=True)
                product_url = urljoin(category_url, link_elem['href']) if link_elem else ''
                product_price = price_elem.get_text(strip=True) if price_elem else 'N/A'
                
                products.append({
                    'Category': category_name,
                    'Product Name': product_name,
                    'Price': product_price,
                    'Product URL': product_url
                })
        
        return products
    
    except Exception as e:
        print(f"Error scraping products from {category_name}: {e}")
        return []

# Main execution
print("="*100)
print(f"Starting to scrape: {BASE_URL}")
print("="*100)

# Step 1: Get all categories
print("\nStep 1: Fetching categories...")
categories = get_categories(BASE_URL)
print(f"Found {len(categories)} categories\n")

# Step 2: Get products from each category
all_products = []
for i, category in enumerate(categories, 1):
    print(f"[{i}/{len(categories)}] Scraping category: {category['name']}")
    
    products = get_products_from_category(category['url'], category['name'])
    all_products.extend(products)
    
    print(f"  → Found {len(products)} products")
    
    # Be respectful to the server - add delay
    time.sleep(1)

print("\n" + "="*100)

# Step 3: Create DataFrame and display
if all_products:
    df = pd.DataFrame(all_products)
    
    print(f"\nTotal products scraped: {len(all_products)}")
    print("="*100)
    print("\nPRODUCTS TABLE:")
    print(df.to_string(index=False))
    print("="*100)
    
    # Export to Excel with formatting
    excel_file = 'products_by_category.xlsx'
    with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='All Products', index=False)
        
        # Create summary sheet
        summary = df.groupby('Category').agg({
            'Product Name': 'count',
            'Price': 'first'
        }).rename(columns={'Product Name': 'Product Count'})
        summary.to_excel(writer, sheet_name='Summary')
    
    print(f"\n✓ Excel file created: {excel_file}")
    
    # Also export to CSV
    df.to_csv('products_by_category.csv', index=False)
    print(f"✓ CSV file created: products_by_category.csv")
    
    # Print summary by category
    print("\n\nSUMMARY BY CATEGORY:")
    print("="*100)
    summary_df = df.groupby('Category')['Product Name'].count().reset_index()
    summary_df.columns = ['Category', 'Product Count']
    print(summary_df.to_string(index=False))
    
else:
    print("\nNo products found. Please check:")
    print("1. The website URL is correct")
    print("2. The website structure - you may need to adjust the selectors")
    print("3. The website allows scraping (check robots.txt)")

print("\n" + "="*100)