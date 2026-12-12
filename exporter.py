#!/usr/bin/env python3
"""
Export module for various file formats
"""

import csv
import json
import os
from typing import List, Dict
from datetime import datetime


def export_csv(products: List[Dict], filename: str = "products.csv"):
    """Export products to CSV file."""
    if not products:
        print("No products to export")
        return False
    
    fieldnames = ['name', 'price', 'rating', 'review_count', 'availability', 'asIN', 'product_url', 'brand', 'category']
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            
            for product in products:
                row = {
                    'name': product.get('name', ''),
                    'price': product.get('price', ''),
                    'rating': product.get('rating', ''),
                    'review_count': product.get('review_count', ''),
                    'availability': product.get('availability', ''),
                    'asin': product.get('asin', ''),
                    'product_url': product.get('product_url', ''),
                    'brand': product.get('brand', ''),
                    'category': product.get('category', '')
                }
                writer.writerow(row)
        
        print(f"✓ Exported {len(products)} products to {filename}")
        return True
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False


def export_json(products: List[Dict], filename: str = "products.json"):
    """Export products to JSON file."""
    if not products:
        print("No products to export")
        return False
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Exported {len(products)} products to {filename}")
        return True
    except Exception as e:
        print(f"Error exporting to JSON: {e}")
        return False


def export_excel(products: List[Dict], filename: str = "products.xlsx"):
    """Export products to Excel file with multiple sheets."""
    try:
        import xlsxwriter
    except ImportError:
        print("xlsxwriter not installed. Install with: pip install xlsxwriter")
        return False
    
    if not products:
        print("No products to export")
        return False
    
    try:
        # Create workbook
        workbook = xlsxwriter.Workbook(filename)
        
        # Sheet 1: Current Products
        worksheet = workbook.add_worksheet('Products')
        
        # Headers
        headers = ['Name', 'Price', 'Rating', 'Reviews', 'Availability', 'ASIN', 'URL']
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, workbook.add_format({'bold': True}))
        
        # Data
        for row, product in enumerate(products, 1):
            worksheet.write(row, 0, product.get('name', ''))
            worksheet.write(row, 1, product.get('price', ''))
            worksheet.write(row, 2, product.get('rating', ''))
            worksheet.write(row, 3, product.get('review_count', ''))
            worksheet.write(row, 4, product.get('availability', ''))
            worksheet.write(row, 5, product.get('asin', ''))
            worksheet.write(row, 6, product.get('product_url', ''))
        
        # Sheet 2: Price History (if available)
        try:
            from database import get_all_price_history
            history = get_all_price_history(50)
            if history:
                history_sheet = workbook.add_worksheet('Price History')
                headers = ['ASIN', 'Name', 'Date', 'Price']
                for col, header in enumerate(headers):
                    history_sheet.write(0, col, header, workbook.add_format({'bold': True}))
                
                for row, entry in enumerate(history, 1):
                    history_sheet.write(row, 0, entry.get('asin', ''))
                    history_sheet.write(row, 1, entry.get('name', ''))
                    history_sheet.write(row, 2, str(entry.get('date', '')))
                    history_sheet.write(row, 3, entry.get('price', ''))
        except:
            pass
        
        # Sheet 3: Alerts (if available)
        try:
            from database import get_pending_alerts
            alerts = get_pending_alerts()
            if alerts:
                alerts_sheet = workbook.add_worksheet('Price Alerts')
                headers = ['ASIN', 'Name', 'Old Price', 'New Price', 'Drop %']
                for col, header in enumerate(headers):
                    alerts_sheet.write(0, col, header, workbook.add_format({'bold': True}))
                
                for row, alert in enumerate(alerts, 1):
                    alerts_sheet.write(row, 0, alert.get('asin', ''))
                    alerts_sheet.write(row, 1, alert.get('name', ''))
                    alerts_sheet.write(row, 2, alert.get('old_price', ''))
                    alerts_sheet.write(row, 3, alert.get('new_price', ''))
                    alerts_sheet.write(row, 4, alert.get('drop_percent', ''))
        except:
            pass
        
        workbook.close()
        print(f"✓ Exported {len(products)} products to {filename}")
        return True
    except Exception as e:
        print(f"Error exporting to Excel: {e}")
        return False


def export_pdf(products: List[Dict], filename: str = "products_report.pdf"):
    """Export products to PDF report."""
    try:
        import pdfkit
    except ImportError:
        print("pdfkit not installed. Install with: pip install pdfkit and wkhtmltopdf")
        return False
    
    if not products:
        print("No products to export")
        return False
    
    try:
        # Generate HTML content
        html = generate_pdf_html(products)
        
        # Configure PDF options
        options = {
            'page-size': 'Letter',
            'margin-top': '0.75in',
            'margin-right': '0.75in',
            'margin-bottom': '0.75in',
            'margin-left': '0.75in',
            'encoding': "UTF-8"
        }
        
        # Generate PDF
        pdfkit.from_string(html, filename, options=options)
        print(f"✓ Exported {len(products)} products to {filename}")
        return True
    except Exception as e:
        print(f"Error exporting to PDF: {e}")
        return False


def generate_pdf_html(products: List[Dict]) -> str:
    """Generate HTML content for PDF export."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            h1 { color: #333; border-bottom: 2px solid #333; padding-bottom: 10px; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #4CAF50; color: white; }
            tr:nth-child(even) { background-color: #f2f2f2; }
            .price { color: green; font-weight: bold; }
            .in-stock { color: green; }
            .out-of-stock { color: red; }
            .rating { color: #FFA500; }
        </style>
    </head>
    <body>
        <h1>Product Report</h1>
        <p>Generated on: {}</p>
        <p>Total Products: {}</p>
        <table>
            <tr>
                <th>Name</th>
                <th>Price</th>
                <th>Rating</th>
                <th>Reviews</th>
                <th>Availability</th>
            </tr>
    """.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), len(products))
    
    for product in products:
        availability_class = 'in-stock' if product.get('availability', '').lower() in ['in stock', 'available'] else 'out-of-stock'
        availability_text = product.get('availability', 'Unknown')
        
        html += f"""
            <tr>
                <td>{product.get('name', 'N/A')}</td>
                <td class="price">${product.get('price', 'N/A')}</td>
                <td class="rating">{product.get('rating', 'N/A')} ★</td>
                <td>{product.get('review_count', 'N/A')}</td>
                <td class="{availability_class}">{availability_text}</td>
            </tr>
        """
    
    html += """
        </table>
    </body>
    </html>
    """
    
    return html


def export_all_formats(products: List[Dict], prefix: str = "products"):
    """Export to all supported formats."""
    print(f"\nExporting {len(products)} products to all formats...")
    
    success = True
    success &= export_csv(products, f"{prefix}.csv")
    success &= export_json(products, f"{prefix}.json")
    success &= export_excel(products, f"{prefix}.xlsx")
    success &= export_pdf(products, f"{prefix}.pdf")
    
    return success


if __name__ == "__main__":
    # Test with sample data
    sample_products = [
        {
            'name': 'Sample Product 1',
            'price': 99.99,
            'rating': 4.5,
            'review_count': 128,
            'availability': 'In Stock',
            'asin': 'TEST001',
            'product_url': 'https://example.com/product1',
            'brand': 'TestBrand',
            'category': 'Electronics'
        },
        {
            'name': 'Sample Product 2',
            'price': 149.99,
            'rating': 4.2,
            'review_count': 256,
            'availability': 'In Stock',
            'asin': 'TEST002',
            'product_url': 'https://example.com/product2',
            'brand': 'TestBrand',
            'category': 'Electronics'
        }
    ]
    
    export_all_formats(sample_products)