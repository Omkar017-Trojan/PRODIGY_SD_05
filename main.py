#!/usr/bin/env python3
"""
Main entry point for the Web Scraper Application
Provides a menu-driven interface for all features
"""

import os
import sys
import argparse
from datetime import datetime

# Initialize database
from database import init_database, get_all_products, get_all_price_history

# Import scraper
from scraper import WebScraper

# Import GUI
from search_gui import SearchGUI

# Import exporters
from exporter import export_csv, export_json, export_excel, export_pdf

# Import alerts
from alerts import AlertManager


def print_banner():
    """Print application banner."""
    print("""
============================================================
              INTELLIGENT WEB SCRAPER
============================================================

  Features:
  [1] Price Monitoring & Drop Detection
  [2] Email & SMS Alerts
  [3] Multiple Export Formats (CSV, JSON, Excel, PDF)
  [4] Interactive Search & Filter
============================================================
    """)


def print_menu():
    """Print main menu options."""
    print("""
Main Menu:
==========

1. Scrape Products from Website
2. Monitor Price Drops
3. Export Data (CSV, JSON, Excel, PDF)
4. Interactive Search & Filter
5. View Price History
6. Setup Alerts (Email/SMS)
7. Exit

Enter your choice (1-7): """, end="")


def setup_alerts():
    """Configure alert recipients."""
    print("\nAlert Configuration")
    print("-" * 30)
    
    email = input("Recipient email (press Enter to skip): ").strip()
    if email:
        print("Email alerts will be sent to: {}".format(email))
    
    sms = input("Recipient phone (format: 1234567890, press Enter to skip): ").strip()
    carrier = input("Carrier (verizon/att/tmobile/sprint, default: verizon): ").strip() or "verizon"
    if sms:
        print("SMS alerts will be sent to: {} ({})".format(sms, carrier))
    
    if email or sms:
        AlertManager(email, sms, carrier)
        print("[OK] Alerts configured!")
    else:
        print("[!] No alert recipients configured")


def scrape_products():
    """Interactive product scraping."""
    print("\nWeb Scraping")
    print("-" * 30)
    
    site = input("Site to scrape [amazon/bestbuy] (default: bestbuy): ").strip().lower()
    if site not in ['amazon', 'bestbuy']:
        site = 'bestbuy'
    
    query = input("Search query: ").strip()
    if not query:
        print("Search query cannot be empty!")
        return
    
    try:
        pages = int(input("Number of pages to scrape (default: 3): ") or "3")
    except:
        pages = 3
    
    threshold = float(input("Price drop threshold % (default: 5.0): ") or "5.0")
    
    print("\nScraping {} for: '{}'...".format(site, query))
    print("This may take a few minutes...\n")
    
    try:
        # Initialize database
        init_database()
        
        scraper = WebScraper(site)
        scraper.search(query, pages)
        
        if scraper.products:
            # Monitor for price drops
            print("\nChecking for price drops...")
            scraper.monitor_prices(threshold)
            
            # Update database
            print("\nSaving to database...")
            scraper.update_database()
            
            # Save results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            prefix = "products_{}_ {}".format(query.replace(' ', '_'), timestamp)
            scraper.save_results(prefix)
            
            print("\n[OK] Scraping complete! Found {} products".format(len(scraper.products)))
        else:
            print("\n[!] No products found")
    
    except Exception as e:
        print("\n[!] Error during scraping: {}".format(e))
    
    finally:
        if 'scraper' in locals():
            scraper.close()


def show_price_history():
    """Display price history from database."""
    print("\nPrice History")
    print("-" * 30)
    
    products = get_all_products()
    if not products:
        print("No products in database")
        return
    
    print("\n{} products in database:\n".format(len(products)))
    print("{:<40} {:>10} {:>8} {:>10}".format('Name', 'Price', 'Rating', 'Reviews'))
    print("-" * 70)
    
    for p in products[:20]:  # Show first 20
        try:
            price = float(p.get('current_price', p.get('price', 0)))
            price_str = "${:.2f}".format(price)
        except:
            price_str = "N/A"
        
        reviews = p.get('reviews', 0)
        rating = p.get('rating', 0)
        
        print("{:<40} {:>10} {:>6.1f} ★ {:>10}".format(
            p['name'][:38], price_str, rating, reviews
        ))
    
    if len(products) > 20:
        print("\n... and {} more".format(len(products) - 20))


def export_data():
    """Export data in various formats."""
    print("\nExport Options")
    print("-" * 30)
    
    products = get_all_products()
    if not products:
        print("No products to export")
        return
    
    print("\nFound {} products".format(len(products)))
    print("1. CSV Format")
    print("2. JSON Format")
    print("3. Excel Format")
    print("4. PDF Report")
    print("5. All Formats")
    
    choice = input("\nChoose export format (1-5): ").strip()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = "products_export_{}".format(timestamp)
    
    if choice == '1':
        export_csv(products, "{}.csv".format(prefix))
    elif choice == '2':
        export_json(products, "{}.json".format(prefix))
    elif choice == '3':
        export_excel(products, "{}.xlsx".format(prefix))
    elif choice == '4':
        export_pdf(products, "{}.pdf".format(prefix))
    elif choice == '5':
        export_all_formats(products, prefix)
    else:
        print("Invalid choice")


def export_all_formats(products, prefix):
    """Export to all formats."""
    print("\nExporting to all formats...")
    success = True
    success = success and export_csv(products, "{}.csv".format(prefix))
    success = success and export_json(products, "{}.json".format(prefix))
    success = success and export_excel(products, "{}.xlsx".format(prefix))
    success = success and export_pdf(products, "{}.pdf".format(prefix))
    
    if success:
        print("\n[OK] All exports completed: {}. *".format(prefix))
    else:
        print("\n[!] Some exports failed (check dependencies)")


def interactive_search():
    """Launch interactive search GUI."""
    print("\nLaunching Interactive Search GUI...")
    
    try:
        import tkinter as tk
        root = tk.Tk()
        app = SearchGUI(root)
        root.mainloop()
    except Exception as e:
        print("GUI error: {}".format(e))


def main():
    """Main entry point with menu system."""
    print_banner()
    
    # Initialize database on startup
    init_database()
    
    while True:
        print_menu()
        
        try:
            choice = input().strip()
        except EOFError:
            break
        
        if choice == '1':
            scrape_products()
        elif choice == '2':
            print("\nMonitoring for price drops...")
        elif choice == '3':
            export_data()
        elif choice == '4':
            interactive_search()
        elif choice == '5':
            show_price_history()
        elif choice == '6':
            setup_alerts()
        elif choice == '7':
            print("\nThank you for using the Web Scraper!")
            print("Happy shopping! Shopping around! Shopping around!")
            break
        else:
            print("\nInvalid choice. Please enter 1-7.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()