#!/usr/bin/env python3
"""
Test Data Generator for Web Scraper Demo
"""

import csv
import json
import random
from typing import List, Dict
from datetime import datetime


# Sample product data
PRODUCTS = {
    "mouse": [
        "Logitech MX Master 3S Wireless Mouse",
        "Microsoft Sculpt Ergonomic Desktop", 
        "Razer DeathAdder V3 Pro Gaming Mouse",
        "Apple Magic Mouse 2",
        "SteelSeries Rival 3 Wireless Gaming Mouse"
    ],
    "keyboard": [
        "Corsair K70 RGB Mechanical Gaming Keyboard",
        "Logitech G915 TKL Wireless Mechanical Keyboard",
        "Keychron K2 Wireless Mechanical Keyboard"
    ]
}


def generate_sample_data(count=50):
    """Generate sample product data."""
    products = []
    asin = 10000000
    
    for i in range(count):
        category = random.choice(list(PRODUCTS.keys()))
        name = random.choice(PRODUCTS[category])
        
        product = {
            'name': name,
            'price': round(random.uniform(20, 300), 2),
            'rating': round(random.uniform(3.5, 4.9), 1),
            'review_count': random.randint(50, 15000),
            'availability': random.choice(["In Stock", "In Stock", "Only 5 left"]),
            'asin': f"B0{asin}",
            'product_url': f"https://amazon.com/dp/B0{asin}",
            'brand': name.split()[0],
            'category': category.capitalize()
        }
        products.append(product)
        asin += 1
    
    return products


def main():
    """Generate and save sample data."""
    products = generate_sample_data(30)
    
    # Save CSV
    with open('products.csv', 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['name', 'price', 'rating', 'review_count', 'availability', 
                      'asin', 'product_url', 'brand', 'category']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(products)
    
    print(f"[OK] Generated {len(products)} sample products")


if __name__ == "__main__":
    main()