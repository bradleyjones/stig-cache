#!/usr/bin/env python3
"""
STIG Documents Scraper

This tool scrapes the DISA STIG downloads website to extract information about
all available STIG documents including their names, upload dates, and download links.
The output is saved as a CSV file.
"""

import csv
import re
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse
import logging
import argparse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class STIGScraper:
    def __init__(self, verify_ssl=True, headless=True):
        self.base_url = "https://www.cyber.mil"
        self.downloads_url = "https://www.cyber.mil/stigs/downloads"
        self.verify_ssl = verify_ssl
        self.headless = headless
        self.driver = None
        
        # Setup Chrome options
        self.chrome_options = Options()
        if headless:
            self.chrome_options.add_argument("--headless")
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
        self.chrome_options.add_argument("--disable-gpu")
        self.chrome_options.add_argument("--window-size=1920,1080")
        self.chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    def setup_driver(self):
        """Initialize and configure the WebDriver"""
        try:
            self.driver = webdriver.Chrome(options=self.chrome_options)
            self.driver.implicitly_wait(10)
            logger.info("WebDriver initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            return False
    
    def cleanup_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            logger.info("WebDriver closed")
    
    def get_page_content(self, url, retries=3):
        """Load page with Selenium and wait for content"""
        for attempt in range(retries):
            try:
                logger.info(f"Loading page {url} (attempt {attempt + 1})")
                self.driver.get(url)
                
                # Wait for page to load
                WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
                
                # Additional wait for dynamic content (JavaScript execution)
                time.sleep(5)
                
                return self.driver.page_source
            except TimeoutException as e:
                logger.warning(f"Attempt {attempt + 1} timed out: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    raise
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    raise
    
    def parse_date(self, date_str):
        """Parse various date formats commonly used on government websites"""
        if not date_str or date_str.strip() == "":
            return None
        
        date_str = date_str.strip()
        
        # Common date formats
        date_formats = [
            "%m/%d/%Y",      # MM/DD/YYYY
            "%m-%d-%Y",      # MM-DD-YYYY
            "%Y-%m-%d",      # YYYY-MM-DD
            "%d %b %Y",      # DD Mon YYYY
            "%b %d, %Y",     # Mon DD, YYYY
            "%B %d, %Y",     # Month DD, YYYY
            "%d-%b-%Y",      # DD-Mon-YYYY
            "%d/%m/%Y",      # DD/MM/YYYY
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        # If no format matches, return the original string
        logger.warning(f"Could not parse date: {date_str}")
        return date_str
    
    def extract_stig_documents(self):
        """Extract STIG document information from the downloads page"""
        logger.info("Starting STIG document extraction")
        
        # Initialize WebDriver first
        if not self.setup_driver():
            logger.error("Failed to initialize WebDriver")
            return []
        
        try:
            # Load the page
            html_content = self.get_page_content(self.downloads_url)
            
            # Import BeautifulSoup here since we still need it for HTML parsing
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            documents = []
            
            # Debug: Save HTML content to file for analysis
            with open('debug_page.html', 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info("Saved page content to debug_page.html for analysis")
            
            # Look for table rows containing STIG documents
            # Based on the provided HTML structure, we need to find <tr> elements
            table_rows = soup.find_all('tr')
            logger.info(f"Found {len(table_rows)} table rows on the page")
            
            for row in table_rows:
                # Look for table cells within each row
                cells = row.find_all('td')
                print(cells)
                
                # We expect at least 5 columns based on the structure
                if len(cells) >= 5:
                    # Column 1: Document name
                    doc_name = cells[0].get_text(strip=True)
                    
                    # Column 3: Date (index 2)
                    upload_date = cells[2].get_text(strip=True)
                    print(upload_date)
                    
                    # Column 5: Download button (index 4)
                    # Look for button with data-link attribute
                    download_button = cells[4].find('button', class_='downloadButton')
                    if download_button and download_button.get('data-link'):
                        download_url = download_button.get('data-link')
                        
                        # Parse and format the date
                        formatted_date = self.parse_date(upload_date) if upload_date else 'Unknown'
                        
                        # Only add if we have all required information
                        if doc_name and download_url:
                            documents.append({
                                'name': doc_name,
                                'upload_date': formatted_date,
                                'download_url': download_url
                            })
                            logger.info(f"Found STIG: {doc_name} - {formatted_date}")
            
            # Remove duplicates based on download URL
            seen_urls = set()
            unique_documents = []
            for doc in documents:
                if doc['download_url'] not in seen_urls:
                    seen_urls.add(doc['download_url'])
                    unique_documents.append(doc)
            
            logger.info(f"Found {len(unique_documents)} unique STIG documents")
            return unique_documents
            
        except Exception as e:
            logger.error(f"Error extracting STIG documents: {e}")
            return []
        finally:
            # Always cleanup the driver
            self.cleanup_driver()
    
    def extract_date_from_text(self, text):
        """Extract date from text using regex patterns"""
        if not text:
            return None
        
        # Common date patterns
        date_patterns = [
            r'\b\d{1,2}/\d{1,2}/\d{4}\b',           # MM/DD/YYYY or M/D/YYYY
            r'\b\d{1,2}-\d{1,2}-\d{4}\b',           # MM-DD-YYYY or M-D-YYYY
            r'\b\d{4}-\d{1,2}-\d{1,2}\b',           # YYYY-MM-DD or YYYY-M-D
            r'\b\w+ \d{1,2}, \d{4}\b',              # Month DD, YYYY
            r'\b\d{1,2} \w+ \d{4}\b',               # DD Month YYYY
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                date_str = match.group()
                parsed_date = self.parse_date(date_str)
                if parsed_date and parsed_date != date_str:
                    return parsed_date
        
        return None
    
    def save_to_csv(self, documents, filename='stig_documents.csv'):
        """Save documents to CSV file"""
        logger.info(f"Saving {len(documents)} documents to {filename}")
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['name', 'upload_date', 'download_url']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for doc in documents:
                writer.writerow(doc)
        
        logger.info(f"CSV file saved as {filename}")
    
    def run(self, output_file='stig_documents.csv'):
        """Main execution method"""
        logger.info("Starting STIG scraper")
        
        documents = self.extract_stig_documents()
        
        if documents:
            self.save_to_csv(documents, output_file)
            print(f"Successfully extracted {len(documents)} STIG documents")
            print(f"Output saved to: {output_file}")
            
            # Display first few results
            print("\nFirst 5 documents found:")
            for i, doc in enumerate(documents[:5], 1):
                print(f"{i}. {doc['name']}")
                print(f"   Date: {doc['upload_date']}")
                print(f"   URL: {doc['download_url']}")
                print()
        else:
            print("No STIG documents found. The website structure may have changed.")
            print("Please check the website manually and update the scraper if needed.")

def main():
    parser = argparse.ArgumentParser(description='Scrape STIG documents from cyber.mil')
    parser.add_argument('-o', '--output', default='stig_documents.csv',
                        help='Output CSV filename (default: stig_documents.csv)')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Enable verbose logging')
    parser.add_argument('--no-ssl-verify', action='store_true',
                        help='Disable SSL certificate verification (use with caution)')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    scraper = STIGScraper(verify_ssl=not args.no_ssl_verify)
    scraper.run(args.output)

if __name__ == "__main__":
    main()

