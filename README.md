# Web Scraper - Product Data Extractor

An intelligent, efficient web scraper that extracts product information from e-commerce websites and provides advanced features like price monitoring, alerts, and multiple export formats.

## Features

### Core Scraping
- **Website Support**: Amazon, Best Buy, Walmart (configurable)
- **Intelligent Extraction**: Names, prices, ratings, reviews, availability
- **Multiple Pages**: Crawl through search result pagination
- **Duplicate Detection**: Automatic deduplication using ASIN/Product ID

### Price Monitoring
- **Historical Tracking**: SQLite database for price history
- **Drop Detection**: Alert when prices fall by configurable percentage
- **Trend Analysis**: View price trends over time

### Alert System
- **Email Alerts**: SMTP email notifications
- **SMS Alerts**: Email-to-SMS gateway or Twilio API
- **Custom Thresholds**: Configure price drop percentages

### Export Options
- **CSV**: Comma-separated values for spreadsheets
- **JSON**: Structured data for APIs
- **Excel**: Multiple sheets with product data and history
- **PDF**: Professional reports with charts

### Interactive Search
- **Filter by Price**: Set price range sliders
- **Filter by Rating**: Minimum star rating filter
- **Text Search**: Real-time name/brand search
- **Sort Options**: Sort by price, rating, name

## Requirements

```bash
pip install selenium pandas xlsxwriter webdriver-manager
# Optional for SMS: pip install twilio
# Optional for PDF: pip install pdfkit (requires wkhtmltopdf)
```

## Installation

### Option 1: Full Selenium Scraping (requires Chrome)
1. Download and install Chrome/Chromium
2. Install ChromeDriver matching your Chrome version
3. Install Python dependencies

### Option 2: Demo Mode (No Chrome Required)
If Chrome/Selenium is blocked (corporate firewall, antivirus), use the simple scraper:

```bash
# Install dependencies (selenium still needed for imports)
pip install pandas xlsxwriter

# Run the simple scraper
python scraper_simple.py
```

## Usage

### Option 1: Full Selenium Scraping (requires Chrome)
```bash
# Basic scraping
python main.py

# Or use CLI arguments
python main.py --query "headphones" --site amazon --pages 5 --monitor --threshold 10
```

### Option 2: Demo Mode (No Chrome Required)
If Chrome/Selenium is blocked (corporate firewall, antivirus), use the simple scraper:

```bash
# Generate sample product data
python scraper_simple.py

# Then run the main app
python main.py
```

### Menu Interface
```
Main Menu:
==========

1. 🔎 Scrape Products from Website
2. 📈 Monitor Price Drops
3. 📤 Export Data (CSV, JSON, Excel, PDF)
4. 🔍 Interactive Search & Filter
5. 📊 View Price History
6. ⚙️  Setup Alerts (Email/SMS)
7. 🚪 Exit
```

## File Structure

```
web_scraper/
├── main.py              # Main entry point with menu system
├── scraper.py           # Core web scraping logic
├── database.py          # SQLite database for price tracking
├── exporter.py          # CSV, JSON, Excel, PDF export
├── alerts.py            # Email and SMS alert system
├── search_gui.py        # Interactive search/filter UI
├── config.py            # Configuration settings
├── price_history.db     # SQLite database (created on first run)
└── products.csv         # Latest scraped products
```

## Scraping Example

```
🌐 Web Scraping
------------------------------

Search query: wireless headphones
Number of pages to scrape: 3
Price drop threshold %: 5.0

Scraping amazon for: 'wireless headphones'...
  Scraping page 1...
  Scraping page 2...
  Scraping page 3...

✅ Scraping complete! Found 96 products

📉 Checking for price drops...
💾 Saving to database...

✅ All exports completed: products_export_20261212_*
```

## Interactive Search Features

```
[SEARCH WINDOW]
Search: [__________________] [APPLY] [RESET] [EXPORT]

Filters:
- Min Price: [0.00]  Max Price: [_______]
- Min Rating: [0.0] ★

[Results Table]
Name                  | Price  | Rating | Reviews | Availability
Sony WH-1000XM4       | $299.99| 4.7 ★  | 5283    | In Stock
Apple AirPods Pro     | $249.99| 4.5 ★  | 12504   | In Stock
...

Double-click any row for details!
```

## Alert Configuration

```
📧 Alert Configuration
------------------------------

Recipient email (press Enter to skip): user@example.com
Recipient phone (format: 1234567890, press Enter to skip): 1234567890
Carrier (verizon/att/tmobile/sprint, default: verizon): verizon

Email alerts will be sent to: user@example.com
SMS alerts will be sent to: 1234567890 (verizon)
✓ Alerts configured!
```

## Export Examples

### CSV Output
```csv
name,price,rating,review_count,availability,asin,product_url,brand,category
Sony WH-1000XM4,299.99,4.7,5283,In Stock,B095Z6H7SJ,https://...,Sony,Electronics
```

### Excel Output
- Sheet 1: Current Products (Name, Price, Rating, Reviews, etc.)
- Sheet 2: Price History (Last 50 price changes)
- Sheet 3: Price Alerts (Detected drops)

### PDF Report
- Professional formatted report
- Product table with all details
- Generated on current date

## Configuration

Edit `config.py` to customize:
- User-Agent strings
- Request delays
- Price drop thresholds
- Database paths
- Site selectors

## License

Built as part of Prodigy Infotech internship tasks.