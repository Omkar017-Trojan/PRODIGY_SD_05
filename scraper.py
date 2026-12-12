#!/usr/bin/env python3
"""
Main Web Scraper Module
Intelligent product scraper with price monitoring, alerts, and export capabilities
"""

import csv
import json
import os
import time
import random
from typing import List, Dict, Optional
from datetime import datetime

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
except ImportError:
    print("Selenium not installed. Install with: pip install selenium")
    exit(1)

try:
    from webdriver_manager.chrome import ChromeDriverManager
    USING_WEBDRIVER_MANAGER = True
except ImportError:
    USING_WEBDRIVER_MANAGER = False

from config import USER_AGENTS, REQUEST_DELAY, SITE_CONFIGS
from database import init_database, update_product, detect_price_drop, create_price_alert
from exporter import export_csv, export_json, export_excel, export_pdf


class WebScraper:
    """Intelligent web scraper for e-commerce products."""
    
    def __init__(self, site: str = "amazon"):
        """Initialize the scraper with site configuration."""
        self.site = site
        self.config = SITE_CONFIGS.get(site, SITE_CONFIGS["amazon"])
        self.products: List[Dict] = []
        self.driver = None
        
        self._setup_driver()
    
    def _setup_driver(self):
        """Setup Chrome WebDriver with stealth options."""
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Random user agent
        ua = random.choice(USER_AGENTS)
        options.add_argument(f'user-agent={ua}')
        
        # Set window size
        options.add_argument('--window-size=1920,1080')
        
        try:
            if USING_WEBDRIVER_MANAGER:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
            else:
                self.driver = webdriver.Chrome(options=options)
            
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            print(f"Error setting up driver: {e}")
            print("\n💡 To fix this, run: pip install webdriver-manager")
            raise
    
    def _random_delay(self):
        """Apply random delay between requests."""
        delay = random.uniform(REQUEST_DELAY['min'], REQUEST_DELAY['max'])
        time.sleep(delay)
    
    def _scroll_page(self):
        """Scroll the page to load dynamic content."""
        scroll_height = self.driver.execute_script("return document.body.scrollHeight")
        for i in range(0, scroll_height, 500):
            self.driver.execute_script(f"window.scrollTo(0, {i});")
            time.sleep(0.5)
    
    def _extract_product(self, product_element) -> Optional[Dict]:
        """Extract product data from a DOM element with fallback strategies."""
        selectors = self.config['selectors']
        
        def safe_find(elem, selector, default=""):
            """Safely find element with multiple fallback attempts."""
            try:
                # First try the primary selector
                found = elem.find_element(By.CSS_SELECTOR, selector)
                return found.text.strip() if found else default
            except:
                pass
            
            # Try alternative selectors
            alternatives = {
                'name': ['h2 a', 'h3 a', '.product-name', '.title a', '[data-product-name]'],
                'price': ['.price', '.product-price', '[data-price]', '.a-price'],
                'rating': ['.rating', '.star-rating', '.review-rating', '[data-rating]'],
                'reviews': ['.reviews', '.review-count', '[data-reviews]', '.rating-total'],
                'availability': ['.availability', '.stock', '.instock', '.delivery']
            }
            
            if selector in selectors:
                for alt in alternatives.get(selector, []):
                    try:
                        found = elem.find_element(By.CSS_SELECTOR, alt)
                        return found.text.strip() if found else default
                    except:
                        continue
            
            return default
        
        try:
            # Get product name
            name = safe_find(product_element, selectors['name'])
            
            # Get price (handle strikes and deals)
            price = safe_find(product_element, selectors['price'])
            
            # Get rating
            rating = safe_find(product_element, selectors['rating'])
            # Extract just the number from rating (e.g., "4.5 out of 5 stars" -> "4.5")
            if rating and ' ' in rating:
                rating = rating.split()[0]
            
            # Get review count
            reviews = safe_find(product_element, selectors['reviews'])
            if reviews:
                reviews = reviews.replace(',', '').replace('ratings', '').replace('reviews', '').replace('review', '').strip()
            
            # Get availability
            availability = safe_find(product_element, selectors['availability'])
            if availability:
                availability = availability.lower()
                if 'in stock' in availability or 'available' in availability:
                    availability = 'In Stock'
                elif 'out of stock' in availability:
                    availability = 'Out of Stock'
                else:
                    availability = availability.title()
            
            # Get ASIN and URL
            asin = ""
            url = ""
            try:
                link_elem = product_element.find_element(By.TAG_NAME, "a")
                url = link_elem.get_attribute('href')
                if url:
                    if '/dp/' in url:
                        asin = url.split('/dp/')[1].split('/')[0]
                    elif '/product/' in url:
                        asin = url.split('/product/')[1].split('?')[0]
                    else:
                        asin = url.split('/')[-1]
            except:
                pass
            
            return {
                'name': name,
                'price': price,
                'rating': rating,
                'review_count': reviews,
                'availability': availability,
                'asin': asin,
                'product_url': url,
                'brand': '',
                'category': ''
            }
        except Exception as e:
            print("Error extracting product: {}".format(e))
            return None
    
    def search(self, query: str, max_pages: int = 3) -> List[Dict]:
        """
        Search for products and extract data.
        
        Args:
            query: Search term
            max_pages: Maximum number of pages to scrape
        
        Returns:
            List of product dictionaries
        """
        print(f"\nSearching for: {query}")
        print(f"Max pages: {max_pages}")
        
        products = []
        seen_asins = set()
        
        for page in range(1, max_pages + 1):
            url = self.config['base_url'].format(query=query.replace(' ', '+'))
            if page > 1:
                url += f"&page={page}"
            
            print(f"  Scraping page {page}...")
            
            try:
                self.driver.get(url)
                self._scroll_page()
                time.sleep(random.uniform(2, 4))
                
                # Find products
                product_elements = self.driver.find_elements(
                    By.CSS_SELECTOR, 
                    self.config['selectors']['products']
                )
                
                for elem in product_elements:
                    product = self._extract_product(elem)
                    if product and product.get('asin') not in seen_asins:
                        seen_asins.add(product['asin'])
                        products.append(product)
                
                # Check for more pages
                if page < max_pages:
                    try:
                        next_btn = self.driver.find_element(By.XPATH, "//a[contains(@aria-label, 'Next page')]")
                        if not next_btn.is_displayed():
                            break
                    except:
                        break
                
                self._random_delay()
                
            except Exception as e:
                print(f"  Error on page {page}: {e}")
                continue
        
        self.products = products
        print(f"  Found {len(products)} unique products")
        return products
    
    def monitor_prices(self, threshold: float = 5.0):
        """Monitor price drops for tracked products."""
        print("\nMonitoring price drops...")
        
        for product in self.products:
            asin = product.get('asin')
            price_str = product.get('price', '')
            
            # Clean price
            try:
                price = float(price_str.replace('$', '').replace(',', '').strip())
            except:
                continue
            
            # Check for drop
            drop_info = detect_price_drop(asin, price, threshold)
            if drop_info:
                print(f"  ⚠️ Price drop detected: {product['name']}")
                create_price_alert(
                    asin, product['name'],
                    drop_info['previous_price'],
                    price, drop_info['drop_percent']
                )
    
    def update_database(self):
        """Update database with current product information."""
        print("\nUpdating database...")
        
        for product in self.products:
            asin = product.get('asin')
            if not asin:
                continue
            
            # Parse rating
            try:
                rating = float(product.get('rating', 0))
            except:
                rating = 0.0
            
            # Parse reviews
            try:
                reviews = int(product.get('review_count', 0).replace(',', ''))
            except:
                reviews = 0
            
            update_product(
                asin=asin,
                name=product.get('name', ''),
                current_price=product.get('price', ''),
                rating=rating,
                reviews=reviews,
                availability=product.get('availability', '')
            )
        
        print(f"  Database updated with {len(self.products)} products")
    
    def save_results(self, prefix: str = "products"):
        """Save results to CSV."""
        # Prepare data for export
        export_data = []
        for p in self.products:
            export_data.append({
                'name': p.get('name', ''),
                'price': p.get('price', ''),
                'rating': p.get('rating', ''),
                'review_count': p.get('review_count', ''),
                'availability': p.get('availability', ''),
                'asin': p.get('asin', ''),
                'product_url': p.get('product_url', ''),
                'brand': p.get('brand', ''),
                'category': p.get('category', '')
            })
        
        # Export to CSV
        export_csv(export_data, f"{prefix}.csv")
        print(f"  Results saved to {prefix}.csv")
    
    def close(self):
        """Close the WebDriver."""
        if self.driver:
            self.driver.quit()
            print("\nWebDriver closed")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Intelligent Web Scraper')
    parser.add_argument('--query', type=str, help='Search query')
    parser.add_argument('--site', type=str, default='amazon', help='Site to scrape')
    parser.add_argument('--pages', type=int, default=3, help='Number of pages')
    parser.add_argument('--monitor', action='store_true', help='Enable price monitoring')
    parser.add_argument('--threshold', type=float, default=5.0, help='Price drop threshold')
    parser.add_argument('--export', type=str, default='products', help='Export filename prefix')
    
    args = parser.parse_args()
    
    # Initialize database
    init_database()
    
    scraper = None
    try:
        scraper = WebScraper(args.site)
        
        if args.query:
            scraper.search(args.query, args.pages)
            
            if args.monitor:
                scraper.monitor_prices(args.threshold)
            
            scraper.update_database()
            scraper.save_results(args.export)
        else:
            print("Please provide a search query with --query")
    
    finally:
        if scraper:
            scraper.close()


if __name__ == "__main__":
    main()