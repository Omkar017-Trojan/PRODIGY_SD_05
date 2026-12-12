#!/usr/bin/env python3
"""
Database module for price history tracking
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional


DATABASE_PATH = "price_history.db"


def init_database():
    """Initialize the SQLite database with required tables."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Create price history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asin TEXT NOT NULL,
            name TEXT NOT NULL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            price REAL NOT NULL,
            availability TEXT,
            rating REAL,
            reviews INTEGER,
            UNIQUE(asin, date)
        )
    ''')
    
    # Create price alerts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS price_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asin TEXT NOT NULL,
            name TEXT NOT NULL,
            old_price REAL NOT NULL,
            new_price REAL NOT NULL,
            drop_percent REAL NOT NULL,
            alert_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            alerted INTEGER DEFAULT 0
        )
    ''')
    
    # Create products table for current data
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            asin TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            current_price REAL,
            rating REAL,
            reviews INTEGER,
            availability TEXT,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def save_price_history(product: Dict):
    """Save a product's price history entry."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO price_history 
            (asin, name, price, availability, rating, reviews)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            product.get('asin'),
            product.get('name'),
            product.get('price'),
            product.get('availability'),
            product.get('rating'),
            product.get('review_count')
        ))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving price history: {e}")
        return False
    finally:
        conn.close()


def get_price_history(asin: str, limit: int = 30) -> List[Dict]:
    """Get price history for a product."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT asin, name, date, price, availability, rating, reviews
        FROM price_history 
        WHERE asin = ?
        ORDER BY date DESC
        LIMIT ?
    ''', (asin, limit))
    
    results = cursor.fetchall()
    conn.close()
    
    return [
        {
            'asin': row[0],
            'name': row[1],
            'date': row[2],
            'price': row[3],
            'availability': row[4],
            'rating': row[5],
            'reviews': row[6]
        }
        for row in results
    ]


def get_all_price_history(limit: int = 100) -> List[Dict]:
    """Get recent price history entries."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT asin, name, date, price
        FROM price_history
        ORDER BY date DESC
        LIMIT ?
    ''', (limit,))
    
    results = cursor.fetchall()
    conn.close()
    
    return [
        {
            'asin': row[0],
            'name': row[1],
            'date': row[2],
            'price': row[3]
        }
        for row in results
    ]


def detect_price_drop(asin: str, current_price: float, threshold: float = 5.0) -> Optional[Dict]:
    """Detect if price has dropped significantly."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT price FROM price_history 
        WHERE asin = ? 
        ORDER BY date DESC 
        LIMIT 2
    ''', (asin,))
    
    results = cursor.fetchall()
    conn.close()
    
    if len(results) >= 2:
        previous_price = results[1][0]
        if previous_price > 0:
            drop_percent = ((previous_price - current_price) / previous_price) * 100
            if drop_percent >= threshold:
                return {
                    'asin': asin,
                    'previous_price': previous_price,
                    'current_price': current_price,
                    'drop_percent': round(drop_percent, 2)
                }
    
    return None


def create_price_alert(asin: str, name: str, old_price: float, new_price: float, drop_percent: float):
    """Create a price drop alert entry."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO price_alerts 
        (asin, name, old_price, new_price, drop_percent)
        VALUES (?, ?, ?, ?, ?)
    ''', (asin, name, old_price, new_price, drop_percent))
    
    conn.commit()
    conn.close()


def get_pending_alerts() -> List[Dict]:
    """Get alerts that haven't been sent yet."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, asin, name, old_price, new_price, drop_percent
        FROM price_alerts 
        WHERE alerted = 0
    ''')
    
    results = cursor.fetchall()
    conn.close()
    
    return [
        {
            'id': row[0],
            'asin': row[1],
            'name': row[2],
            'old_price': row[3],
            'new_price': row[4],
            'drop_percent': row[5]
        }
        for row in results
    ]


def mark_alert_sent(alert_id: int):
    """Mark an alert as sent."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('UPDATE price_alerts SET alerted = 1 WHERE id = ?', (alert_id,))
    conn.commit()
    conn.close()


def update_product(asin: str, name: str, current_price: float, 
                   rating: float, reviews: int, availability: str):
    """Update or insert current product data."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO products 
        (asin, name, current_price, rating, reviews, availability, last_updated)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (asin, name, current_price, rating, reviews, availability, datetime.now()))
    
    conn.commit()
    conn.close()


def get_products(sort_by: str = 'name', filter_price: tuple = None, 
                 filter_rating: float = None) -> List[Dict]:
    """Get filtered and sorted products."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    query = "SELECT asin, name, current_price, rating, reviews, availability, last_updated FROM products"
    conditions = []
    
    if filter_price:
        conditions.append(f"current_price BETWEEN {filter_price[0]} AND {filter_price[1]}")
    if filter_rating:
        conditions.append(f"rating >= {filter_rating}")
    
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    
    valid_sorts = ['name', 'current_price', 'rating', 'reviews', 'last_updated']
    if sort_by not in valid_sorts:
        sort_by = 'name'
    
    query += f" ORDER BY {sort_by}"
    
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    
    return [
        {
            'asin': row[0],
            'name': row[1],
            'price': row[2],
            'rating': row[3],
            'reviews': row[4],
            'availability': row[5],
            'last_updated': row[6]
        }
        for row in results
    ]


def get_all_products() -> List[Dict]:
    """Get all current products."""
    return get_products()


if __name__ == "__main__":
    init_database()
    print("Database initialized successfully!")