#!/usr/bin/env python3
"""
Interactive Search GUI for the Web Scraper
Filter and search through scraped products
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import List, Dict
import csv


class SearchGUI:
    """Interactive search and filter interface for products."""
    
    def __init__(self, root):
        """Initialize the search GUI."""
        self.root = root
        self.products: List[Dict] = []
        self.filtered_products: List[Dict] = []
        
        self.root.title("Product Search & Filter")
        self.root.geometry("900x600")
        self.root.configure(bg="#f0f0f0")
        
        self.create_widgets()
        self.load_sample_data()
    
    def create_widgets(self):
        """Create and arrange all widgets."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="Product Search & Filter",
            font=("Helvetica", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=6, pady=(0, 15))
        
        # Filter controls
        filter_frame = ttk.LabelFrame(main_frame, text="Filters", padding="10")
        filter_frame.grid(row=1, column=0, columnspan=6, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Search entry
        ttk.Label(filter_frame, text="Search:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(filter_frame, textvariable=self.search_var, width=30)
        self.search_entry.grid(row=0, column=1, padx=(0, 15))
        self.search_entry.bind("<KeyRelease>", self.apply_filters)
        
        # Price range
        ttk.Label(filter_frame, text="Min Price:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.min_price_var = tk.StringVar(value="0")
        self.min_price_entry = ttk.Entry(filter_frame, textvariable=self.min_price_var, width=8)
        self.min_price_entry.grid(row=0, column=3, padx=(0, 10))
        
        ttk.Label(filter_frame, text="Max Price:").grid(row=0, column=4, sticky=tk.W, padx=(0, 5))
        self.max_price_var = tk.StringVar()
        self.max_price_entry = ttk.Entry(filter_frame, textvariable=self.max_price_var, width=8)
        self.max_price_entry.grid(row=0, column=5, padx=(0, 10))
        
        # Rating filter
        ttk.Label(filter_frame, text="Min Rating:").grid(row=0, column=6, sticky=tk.W, padx=(0, 5))
        self.rating_var = tk.DoubleVar(value=0.0)
        self.rating_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.rating_var,
            values=[0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5],
            width=5,
            state="readonly"
        )
        self.rating_combo.current(0)
        self.rating_combo.grid(row=0, column=7, padx=(0, 10))
        
        # Action buttons
        self.apply_btn = ttk.Button(filter_frame, text="APPLY", command=self.apply_filters, width=8)
        self.apply_btn.grid(row=0, column=8, padx=(0, 5))
        
        self.reset_btn = ttk.Button(filter_frame, text="RESET", command=self.reset_filters, width=8)
        self.reset_btn.grid(row=0, column=9, padx=(0, 5))
        
        self.export_btn = ttk.Button(filter_frame, text="EXPORT", command=self.export_results, width=8)
        self.export_btn.grid(row=0, column=10)
        
        # Results table
        tree_frame = ttk.Frame(main_frame)
        tree_frame.grid(row=2, column=0, columnspan=6, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Scrollbars
        tree_scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        tree_scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        
        # Treeview
        columns = ('name', 'price', 'rating', 'reviews', 'availability')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            yscrollcommand=tree_scroll_y.set,
            xscrollcommand=tree_scroll_x.set
        )
        
        # Configure scrollbars
        tree_scroll_y.config(command=self.tree.yview)
        tree_scroll_x.config(command=self.tree.xview)
        
        # Define headings
        self.tree.heading('name', text='Name')
        self.tree.heading('price', text='Price ($)')
        self.tree.heading('rating', text='Rating')
        self.tree.heading('reviews', text='Reviews')
        self.tree.heading('availability', text='Availability')
        
        # Define column widths
        self.tree.column('name', width=250, anchor=tk.W)
        self.tree.column('price', width=100, anchor=tk.E)
        self.tree.column('rating', width=80, anchor=tk.W)
        self.tree.column('reviews', width=80, anchor=tk.E)
        self.tree.column('availability', width=100, anchor=tk.W)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scroll_y.grid(row=0, column=1, sticky=tk.NS)
        tree_scroll_x.grid(row=1, column=0, sticky=tk.EW)
        
        # Configure weights
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(2, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Bind double-click to view details
        self.tree.bind("<Double-1>", self.show_product_details)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=3, column=0, columnspan=6, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def load_sample_data(self):
        """Load sample product data for demonstration."""
        # Try to load from CSV if exists
        if os.path.exists('products.csv'):
            self.load_from_csv('products.csv')
        else:
            # Sample data
            self.products = [
                {
                    'name': 'Sony WH-1000XM4 Wireless Headphones',
                    'price': '299.99',
                    'rating': '4.7',
                    'review_count': '5283',
                    'availability': 'In Stock',
                    'asin': 'B095Z6H7SJ',
                    'product_url': 'https://amazon.com/dp/B095Z6H7SJ',
                    'brand': 'Sony',
                    'category': 'Electronics'
                },
                {
                    'name': 'Apple AirPods Pro (2nd Generation)',
                    'price': '249.99',
                    'rating': '4.5',
                    'review_count': '12504',
                    'availability': 'In Stock',
                    'asin': 'B0BD61N41G',
                    'product_url': 'https://amazon.com/dp/B0BD61N41G',
                    'brand': 'Apple',
                    'category': 'Electronics'
                },
                {
                    'name': 'Samsung 55\" QLED Q80A Smart TV',
                    'price': '1299.99',
                    'rating': '4.3',
                    'review_count': '3421',
                    'availability': 'In Stock',
                    'asin': 'B08Q76NX2C',
                    'product_url': 'https://amazon.com/dp/B08Q76NX2C',
                    'brand': 'Samsung',
                    'category': 'TVs'
                },
                {
                    'name': 'Logitech MX Master 3 Wireless Mouse',
                    'price': '99.99',
                    'rating': '4.6',
                    'review_count': '8921',
                    'availability': 'In Stock',
                    'asin': 'B0813XDTG4',
                    'product_url': 'https://amazon.com/dp/B0813XDTG4',
                    'brand': 'Logitech',
                    'category': 'Accessories'
                },
                {
                    'name': 'Kindle Paperwhite (2021)',
                    'price': '139.99',
                    'rating': '4.5',
                    'review_count': '6789',
                    'availability': 'In Stock',
                    'asin': 'B094PM4S9S',
                    'product_url': 'https://amazon.com/dp/B094PM4S9S',
                    'brand': 'Amazon',
                    'category': 'E-readers'
                }
            ]
        
        self.filtered_products = self.products.copy()
        self.update_table()
        self.status_var.set(f"Loaded {len(self.products)} products")
    
    def load_from_csv(self, filename):
        """Load products from a CSV file."""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                self.products = list(reader)
            self.status_var.set(f"Loaded {len(self.products)} products from {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load {filename}: {e}")
    
    def update_table(self):
        """Update the results table with filtered products."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add filtered items
        for product in self.filtered_products:
            price = product.get('price', '')
            if price:
                try:
                    price = float(price.replace('$', ''))
                except:
                    pass
            
            self.tree.insert('', tk.END, values=(
                product.get('name', ''),
                price if isinstance(price, str) else f"${price:.2f}",
                product.get('rating', ''),
                product.get('review_count', ''),
                product.get('availability', '')
            ))
        
        self.status_var.set(f"Showing {len(self.filtered_products)} of {len(self.products)} products")
    
    def apply_filters(self, event=None):
        """Apply filters to the product list."""
        search_term = self.search_var.get().lower().strip()
        min_price = self.min_price_var.get().strip()
        max_price = self.max_price_var.get().strip()
        min_rating = self.rating_var.get()
        
        # Parse prices
        try:
            min_price_val = float(min_price) if min_price else 0
        except:
            min_price_val = 0
        
        try:
            max_price_val = float(max_price) if max_price else float('inf')
        except:
            max_price_val = float('inf')
        
        # Filter products
        self.filtered_products = []
        
        for product in self.products:
            # Name search
            if search_term and search_term not in product.get('name', '').lower():
                continue
            
            # Price filter
            try:
                price = float(product.get('price', 0).replace('$', ''))
                if not (min_price_val <= price <= max_price_val):
                    continue
            except:
                continue
            
            # Rating filter
            try:
                rating = float(product.get('rating', 0))
                if rating < min_rating:
                    continue
            except:
                continue
            
            self.filtered_products.append(product)
        
        self.update_table()
    
    def reset_filters(self):
        """Reset all filters."""
        self.search_var.set("")
        self.min_price_var.set("0")
        self.max_price_var.set("")
        self.rating_var.set(0)
        self.filtered_products = self.products.copy()
        self.update_table()
    
    def show_product_details(self, event=None):
        """Show detailed product information."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Info", "Click on a product to view details")
            return
        
        item = self.tree.item(selected[0])
        name = item['values'][0]
        
        # Find full product
        for product in self.filtered_products:
            if product.get('name') == name:
                details = f"""
Product Details
═══════════════

Name: {product.get('name', 'N/A')}
Price: ${product.get('price', 'N/A')}
Rating: {product.get('rating', 'N/A')} ★
Reviews: {product.get('review_count', 'N/A')}
Availability: {product.get('availability', 'N/A')}

ASIN: {product.get('asin', 'N/A')}
Brand: {product.get('brand', 'N/A')}
Category: {product.get('category', 'N/A')}

URL: {product.get('product_url', 'N/A')}
                """
                messagebox.showinfo("Product Details", details)
                break
    
    def export_results(self):
        """Export filtered results to file."""
        if not self.filtered_products:
            messagebox.showinfo("Info", "No products to export")
            return
        
        # Ask for export format
        format_window = tk.Toplevel(self.root)
        format_window.title("Export Format")
        format_window.geometry("300x150")
        
        def export_csv_format():
            try:
                import csv
                with open('search_results.csv', 'w', newline='', encoding='utf-8') as f:
                    fieldnames = ['name', 'price', 'rating', 'review_count', 'availability', 'asin', 'product_url', 'brand', 'category']
                    writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                    writer.writeheader()
                    writer.writerows(self.filtered_products)
                messagebox.showinfo("Success", "Exported to search_results.csv")
                format_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {e}")
        
        def export_json_format():
            try:
                import json
                with open('search_results.json', 'w', encoding='utf-8') as f:
                    json.dump(self.filtered_products, f, indent=2)
                messagebox.showinfo("Success", "Exported to search_results.json")
                format_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {e}")
        
        ttk.Label(format_window, text="Choose export format:", font=("Helvetica", 12)).pack(pady=20)
        
        ttk.Button(format_window, text="CSV", command=export_csv_format, width=10).pack(side=tk.LEFT, padx=20)
        ttk.Button(format_window, text="JSON", command=export_json_format, width=10).pack(side=tk.RIGHT, padx=20)


# Need os import
import os


def main():
    """Application entry point."""
    root = tk.Tk()
    app = SearchGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()