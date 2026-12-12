#!/usr/bin/env python3
"""
Alert system for price monitoring and notifications
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional


# Email configuration (read from config file or environment)
EMAIL_CONFIG = {
    'smtp_server': os.environ.get('SMTP_SERVER', 'smtp.gmail.com'),
    'smtp_port': int(os.environ.get('SMTP_PORT', '587')),
    'sender_email': os.environ.get('SENDER_EMAIL', 'dev@example.com'),
    'sender_password': os.environ.get('SENDER_PASSWORD', 'password'),
}


def send_email(recipient: str, subject: str, body: str, is_html: bool = False) -> bool:
    """
    Send an email notification.
    
    Args:
        recipient: Email address to send to
        subject: Email subject
        body: Email body (plain text or HTML)
        is_html: Whether body is HTML
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = recipient
        msg['Subject'] = subject
        
        if is_html:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        text = msg.as_string()
        server.sendmail(EMAIL_CONFIG['sender_email'], recipient, text)
        server.quit()
        
        print(f"✓ Email sent to {recipient}")
        return True
    except Exception as e:
        print(f"✗ Email failed: {e}")
        return False


def send_sms_twilio(to_number: str, message: str) -> bool:
    """
    Send an SMS via Twilio API.
    
    Args:
        to_number: Phone number (with +country code)
        message: SMS content
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        from twilio.rest import Client
        
        account_sid = os.environ.get('TWILIO_SID')
        auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        from_number = os.environ.get('TWILIO_FROM_NUMBER')
        
        if not all([account_sid, auth_token, from_number]):
            print("Twilio credentials not configured")
            return False
        
        client = Client(account_sid, auth_token)
        client.messages.create(
            body=message,
            from_=from_number,
            to=to_number
        )
        
        print(f"✓ SMS sent to {to_number}")
        return True
    except Exception as e:
        print(f"✗ SMS failed: {e}")
        return False


def send_sms_email_gateway(to_number: str, message: str, carrier: str = 'verizon') -> bool:
    """
    Send SMS via email-to-SMS gateway.
    
    Args:
        to_number: Phone number without country code
        message: SMS content
        carrier: Carrier email gateway (verizon, att, etc.)
    
    Returns:
        bool: True if successful, False otherwise
    """
    carrier_gateways = {
        'verizon': '@vtext.com',
        'att': '@txt.att.net',
        'tmobile': '@tmomail.net',
        'sprint': '@messaging.sprintpcs.com',
    }
    
    if carrier not in carrier_gateways:
        print(f"Unknown carrier: {carrier}")
        return False
    
    email = f"{to_number}{carrier_gateways[carrier]}"
    return send_email(email, "Price Alert", message, is_html=False)


def setup_alerts(recipient_email: str = None, recipient_sms: str = None, carrier: str = 'verizon'):
    """Configure alert recipients."""
    AlertManager(recipient_email, recipient_sms, carrier)


class AlertManager:
    """Manages alert notifications for price changes."""
    
    _instance = None
    
    def __new__(cls, recipient_email: str = None, recipient_sms: str = None, carrier: str = 'verizon'):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.recipient_email = recipient_email
            cls._instance.recipient_sms = recipient_sms
            cls._instance.carrier = carrier
            cls._instance.alerts_sent = 0
        return cls._instance
    
    def price_drop_alert(self, asin: str, name: str, old_price: float, 
                        new_price: float, drop_percent: float) -> bool:
        """
        Send price drop alert.
        
        Args:
            asin: Product identifier
            name: Product name
            old_price: Previous price
            new_price: Current (lower) price
            drop_percent: Percentage drop
        
        Returns:
            bool: True if at least one alert was sent
        """
        subject = f"PRICE ALERT: {name} dropped {drop_percent}%"
        
        # Email body (HTML)
        html_body = f"""
        <html>
        <body>
            <h2>Price Drop Alert!</h2>
            <p><strong>{name}</strong></p>
            <p>Price dropped from <span style="color:red;">${old_price:.2f}</span> to 
               <span style="color:green; font-weight:bold;">${new_price:.2f}</span></p>
            <p><strong>Drop: {drop_percent:.1f}%</strong></p>
            <p><a href="https://amazon.com/dp/{asin}">View Product</a></p>
            <hr>
            <small>This alert was generated by the Web Scraper</small>
        </body>
        </html>
        """
        
        # Plain text body
        text_body = f"""
PRICE ALERT: {name}

Price dropped from ${old_price:.2f} to ${new_price:.2f}
Drop: {drop_percent:.1f}%

Product: {asin}
View: https://amazon.com/dp/{asin}

This alert was generated by the Web Scraper
        """
        
        success = False
        
        # Send email if configured
        if self.recipient_email:
            if send_email(self.recipient_email, subject, html_body, is_html=True):
                success = True
        
        # Send SMS if configured
        if self.recipient_sms:
            sms_message = f"PRICEDROP: {name} ${old_price:.2f}->{new_price:.2f} ({drop_percent:.1f}%)"
            if send_sms_email_gateway(self.recipient_sms, sms_message, self.carrier):
                success = True
        
        if success:
            self.alerts_sent += 1
        
        return success
    
    def custom_alert(self, message: str, title: str = "Custom Alert") -> bool:
        """Send a custom alert message."""
        success = False
        
        if self.recipient_email:
            if send_email(self.recipient_email, title, message, is_html=False):
                success = True
        
        if self.recipient_sms:
            if send_sms_email_gateway(self.recipient_sms, message, self.carrier):
                success = True
        
        return success
    
    def send_summary_report(self, products: List[Dict], recipients: List[str] = None) -> bool:
        """Send a daily summary report of all tracked products."""
        if recipients is None:
            recipients = []
            if self.recipient_email:
                recipients.append(self.recipient_email)
            if self.recipient_sms:
                recipients.append(f"{self.recipient_sms}@{self.carrier}_gateway")
        
        subject = f"Daily Product Summary - {len(products)} items"
        
        body = f"""
Daily Product Summary Report
Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Total Products Tracked: {len(products)}

Top 5 Products by Price:
"""
        
        sorted_products = sorted(products, key=lambda x: x.get('price', 0), reverse=True)[:5]
        for i, p in enumerate(sorted_products, 1):
            body += f"{i}. {p.get('name', 'N/A')} - ${p.get('price', 'N/A')}\n"
        
        body += "\n---\nWeb Scraper"
        
        success = False
        for recipient in recipients:
            if send_email(recipient, subject, body, is_html=False):
                success = True
        
        return success


# Convenience function
def send_price_alert(recipient_email: str = None, recipient_sms: str = None,
                    name: str = "", old_price: float = 0.0, new_price: float = 0.0,
                    drop_percent: float = 0.0, asin: str = ""):
    """Quick function to send a price drop alert."""
    manager = AlertManager(recipient_email, recipient_sms)
    return manager.price_drop_alert(asin, name, old_price, new_price, drop_percent)


if __name__ == "__main__":
    # Test the alert system
    print("Testing alert system...")
    print("Note: Email may require valid SMTP credentials")
    
    # Test with dummy data
    success = send_price_alert(
        recipient_email="test@example.com",
        recipient_sms="1234567890",
        name="Test Product",
        old_price=100.0,
        new_price=80.0,
        drop_percent=20.0,
        asin="TEST123"
    )
    
    print(f"Test alert: {'Success' if success else 'Failed (expected - no valid credentials)'}")