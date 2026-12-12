#!/usr/bin/env python3
"""
Simple Web Scraper - No Selenium Required
Uses sample data generation for demo/testing in restricted environments
"""

import csv
import json
import os
import time
import random
from typing import List, Dict
from datetime import datetime

# Import database and other modules
try:
    from database import init_database, update_product, detect_price_drop, create_price_alert
    from exporter import export_csv, export_json, export_excel, export_pdf
except ImportError:
    print("Required modules not found. Run: pip install pandas xlsxwriter")


class SimpleScraper:
    """Simple product generator/scraper that works without Selenium."""
    
    def __init__(self, site: str = "amazon"):
        """Initialize the scraper."""
        self.site = site
        self.products: List[Dict] = []
    
    def scrape_products(self, query: str = "products", max_pages: int = 3) -> List[Dict]:
        """
        Generate/sample product data (simulates scraping).
        In a real environment, this would scrape live websites.
        """
        print(f"\nGenerating products for: {query}")
        print(f"Simulating {max_pages} pages of results...")
        
        self.products = self._generate_sample_products(30)
        print(f"\n[OK] Generated {len(self.products)} products")
        return self.products
    
    def _generate_sample_products(self, count: int) -> List[Dict]:
        """Generate realistic sample product data."""
        
        # Common product templates
        categories = {
            "mouse": [
                ("Logitech MX Master 3S Wireless Mouse", "$99.99", "4.6", "12847"),
                ("Microsoft Sculpt Ergonomic Desktop", "$79.99", "4.3", "8923"),
                ("Razer DeathAdder V3 Pro Gaming Mouse", "$149.99", "4.8", "5671"),
                ("Apple Magic Mouse 2", "$79.99", "4.2", "4532"),
                ("SteelSeries Rival 3 Wireless Gaming Mouse", "$49.99", "4.5", "3218")
            ],
            "keyboard": [
                ("Corsair K70 RGB Mechanical Gaming Keyboard", "$149.99", "4.7", "6542"),
                ("Logitech G915 TKL Wireless Mechanical Keyboard", "$229.99", "4.8", "3421"),
                ("Keychron K2 Wireless Mechanical Keyboard", "$89.99", "4.5", "7890"),
                ("Razer BlackWidow V4 X Mechanical Gaming Keyboard", "$129.99", "4.6", "4567")
            ],
            "headphones": [
                ("Sony WH-1000XM5 Wireless Noise Canceling Headphones", "$349.99", "4.7", "15672"),
                ("Apple AirPods Max", "$549.99", "4.5", "8934"),
                ("Bose QuietComfort 45 Bluetooth Headphones", "$329.00", "4.6", "12345"),
                ("Sennheiser Momentum 4 Wireless Headphones", "$299.95", "4.4", "5678")
            ]
        }
        
        products = []
        asin_counter = 10000000
        
        for category, items in categories.items():
            for name, price, rating, reviews in items:
                asin = f"B0{asin_counter}"
                asin_counter += 1
                
                product = {
                    'name': name,
                    'price': price,
                    'rating': rating,
                    'review_count': reviews,
                    'availability': random.choice(["In Stock", "In Stock", "In Stock", "Only 5 left"]),
                    'asin': asin,
                    'product_url': f"https://amazon.com/dp/{asin}",
                    'brand': name.split()[0],
                    'category': category.capitalize()
                }
                products.append(product)
        
        # Add more random products
        for _ in range(count - len(products)):
            category = random.choice(list(categories.keys()))
            template = random.choice(categories[category])
            asin = f"B0{random.randint(10000000, 99999999)}"
            
            product = {
                'name': template[0],
                'price': f"${random.randint(20, 500)}.{random.randint(0, 99):02d}",
                'rating': f"{random.uniform(3.5, 4.9):.1f}",
                'review_count': str(random.randint(50, 15000)),
                'availability': random.choice(["In Stock", "In Stock", "Only 3 left in stock"]),
                'asin': asin,
                'product_url': f"https://amazon.com/dp/{asin}",
                'brand': template[0].split()[0],
                'category': category.capitalize()
            }
            products.append(product)
        
        return products
    
    def update_database(self):
        """Update database with product information."""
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
            
            # Parse price
            try:
                price = float(product.get('price', '').replace('$', ''))
            except:
                price = 0.0
            
            update_product(
                asin=asin,
                name=product.get('name', ''),
                current_price=price,
                rating=rating,
                reviews=reviews,
                availability=product.get('availability', '')
            )
        
        print("[OK] Database updated with {} products".format(len(self.products)))
    
    def monitor_prices(self, threshold: float = 5.0):
        """Monitor for price drops."""
        print(f"\nMonitoring for price drops (>{threshold}%)...")
        
        drop_count = 0
        for product in self.products:
            asin = product.get('asin')
            price_str = product.get('price', '')
            
            try:
                price = float(price_str.replace('$', ''))
            except:
                continue
            
            drop_info = detect_price_drop(asin, price, threshold)
            if drop_info:
                print("[OK] Price drop: {}".format(product['name']))
                create_price_alert(
                    asin, product['name'],
                    drop_info['previous_price'],
                    price, drop_info['drop_percent']
                )
                drop_count += 1
        
        if drop_count == 0:
            print("\nNo price drops below threshold")
        else:
            print("Detected {} price drops".format(drop_count))
    
    def save_results(self, prefix: str = "products"):
        """Save results to CSV."""
        export_csv(self.products, f"{prefix}.csv")
        print("[OK] Results saved to {}.csv".format(prefix))


def main():
    """Run the simple scraper demo."""
    print("=" * 50)
    print("Simple Web Scraper (No Selenium Required)")
    print("=" * 50)
    
    # Initialize database
    init_database()
    
    # Create scraper
    scraper = SimpleScraper("amazon")
    
    # Scrape (generate) products
    scraper.scrape_products("mouse", 3)
    
    # Update database
    scraper.update_database()
    
    # Monitor prices
    scraper.monitor_prices(5.0)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    scraper.save_results(f"products_{timestamp}")
    
    print("\n[DONE] Complete! {} products generated.".format(len(scraper.products)))
    print("You can now use the Interactive Search GUI!")


if __name__ == "__main__":
    main()