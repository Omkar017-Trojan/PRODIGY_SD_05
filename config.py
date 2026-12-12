#!/usr/bin/env python3
"""
Configuration settings for the Web Scraper
"""

# User-Agent rotation pool
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
]

# Default request settings
DEFAULT_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

# Request delays (in seconds)
REQUEST_DELAY = {
    "min": 2,
    "max": 5
}

# Database settings
DATABASE_PATH = "price_history.db"
CSV_OUTPUT = "products.csv"
DATA_DIR = "scraped_data"

# Price monitoring settings
PRICE_DROP_ALERT_THRESHOLD = 5.0  # Percent
MIN_PRICE_FOR_ALERT = 1.00  # Minimum price to trigger alert

# Site-specific configurations
SITE_CONFIGS = {
    "amazon": {
        "base_url": "https://www.amazon.com/s?k={query}",
        "selectors": {
            "products": "[data-component-type='s-search-result']",
            "name": "h2 a span",
            "price": "[data-a-strike='true'] .a-price-whole, .a-price .a-offscreen",
            "rating": ".a-icon-star-small .a-icon-alt",
            "reviews": ".a-size-base.s-underline-text",
            "availability": ".a-size-mini.a-color-secondary"
        }
    },
    "bestbuy": {
        "base_url": "https://www.bestbuy.com/site/searchpage.jsp?st={query}&page=1",
        "selectors": {
            "products": "div.sku-item",
            "name": "h4.sku-header a",
            "price": "div.priceView-hero-price span",
            "rating": "div.review-rating",
            "reviews": "div.review-count-review",
            "availability": "div.fulfillment-add-to-cart-button"
        }
    },
    "walmart": {
        "base_url": "https://www.walmart.com/search/?query={query}",
        "selectors": {
            "products": "[data-tid='productCard']",
            "name": ".a-size-8 span",
            "price": "[data-automation-id='item-price']",
            "rating": ".rating-star-small",
            "reviews": ".ReviewTitle",
            "availability": "[data-automation-id='item-meta']"
        }
    }
}

# Email alert configuration
ALERT_EMAIL = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your_email@gmail.com",
    "sender_password": "your_app_password",  # Use app password for Gmail
}

# SMS alert configuration (Twilio)
TWILIO_CONFIG = {
    "account_sid": "your_account_sid",
    "auth_token": "your_auth_token",
    "from_number": "+1234567890",  # Your Twilio number
    "to_numbers": []  # Will be populated from config
}