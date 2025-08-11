#!/usr/bin/env python3
"""
STIG Documents Downloader

This tool reads the CSV output from stig_scraper.py and downloads all STIG documents
to a chosen directory with organized folder structure:
document_name/upload_date/downloaded_file

If the upload_date folder already exists, the download is skipped as it's considered
an existing STIG document.
"""

import csv
import os
import re
import logging
import argparse
import requests
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime
import sys

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class STIGDownloader:
    def __init__(self, output_dir="stig_downloads", verify_ssl=True, chunk_size=8192):
        """
        Initialize the STIG downloader
        
        Args:
            output_dir (str): Base directory for downloads
            verify_ssl (bool): Whether to verify SSL certificates
            chunk_size (int): Chunk size for downloads in bytes
        """
        self.output_dir = Path(output_dir)
        self.verify_ssl = verify_ssl
        self.chunk_size = chunk_size
        self.session = None
        
        # Statistics
        self.total_documents = 0
        self.downloaded_count = 0
        self.skipped_count = 0
        self.failed_count = 0
        self.downloaded_documents = []
        self.skipped_documents = []
        self.failed_documents = []
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Output directory: {self.output_dir.absolute()}")
    
    def setup_session(self):
        """Setup requests session with appropriate headers"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.session.verify = self.verify_ssl
        logger.info("HTTP session initialized")
    
    def cleanup_session(self):
        """Close the requests session"""
        if self.session:
            self.session.close()
            self.session = None
            logger.info("HTTP session closed")
    
    def sanitize_filename(self, filename):
        """
        Sanitize filename for filesystem compatibility
        
        Args:
            filename (str): Original filename
            
        Returns:
            str: Sanitized filename
        """
        # Remove or replace invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Remove leading/trailing whitespace and dots
        sanitized = sanitized.strip(' .')
        # Limit length to 255 characters (filesystem limit)
        if len(sanitized) > 255:
            name, ext = os.path.splitext(sanitized)
            max_name_length = 255 - len(ext)
            sanitized = name[:max_name_length] + ext
        
        return sanitized
    
    def sanitize_directory_name(self, dirname):
        """
        Sanitize directory name for filesystem compatibility
        
        Args:
            dirname (str): Original directory name
            
        Returns:
            str: Sanitized directory name
        """
        # Remove or replace invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', dirname)
        # Remove leading/trailing whitespace and dots
        sanitized = sanitized.strip(' .')
        # Limit length
        if len(sanitized) > 255:
            sanitized = sanitized[:255]
        
        return sanitized
    
    def get_filename_from_url(self, url):
        """
        Extract filename from URL
        
        Args:
            url (str): Download URL
            
        Returns:
            str: Extracted filename
        """
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        # If no filename in URL, create a generic one
        if not filename or '.' not in filename:
            filename = f"stig_document_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        
        return self.sanitize_filename(filename)
    
    def should_skip_download(self, doc_name, upload_date):
        """
        Check if download should be skipped based on existing directory structure
        
        Args:
            doc_name (str): Document name
            upload_date (str): Upload date
            
        Returns:
            bool: True if should skip, False otherwise
        """
        sanitized_doc_name = self.sanitize_directory_name(doc_name)
        doc_dir = self.output_dir / sanitized_doc_name / upload_date
        
        # Skip if the upload_date directory already exists
        if doc_dir.exists():
            logger.info(f"Skipping {doc_name} ({upload_date}) - directory already exists")
            return True
        
        return False
    
    def download_file(self, url, file_path):
        """
        Download a file from URL to specified path with progress tracking
        
        Args:
            url (str): Download URL
            file_path (Path): Destination file path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info(f"Downloading: {url}")
            response = self.session.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Get total file size if available
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            
            # Create parent directories if they don't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'wb') as file:
                for chunk in response.iter_content(chunk_size=self.chunk_size):
                    if chunk:
                        file.write(chunk)
                        downloaded_size += len(chunk)
                        
                        # Show progress for large files
                        if total_size > 0 and downloaded_size % (self.chunk_size * 100) == 0:
                            progress = (downloaded_size / total_size) * 100
                            logger.info(f"Progress: {progress:.1f}% ({downloaded_size:,}/{total_size:,} bytes)")
            
            file_size = file_path.stat().st_size
            logger.info(f"Download completed: {file_path.name} ({file_size:,} bytes)")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Download failed for {url}: {e}")
            # Clean up partial file
            if file_path.exists():
                file_path.unlink()
            return False
        except Exception as e:
            logger.error(f"Unexpected error downloading {url}: {e}")
            # Clean up partial file
            if file_path.exists():
                file_path.unlink()
            return False
    
    def process_document(self, doc_name, upload_date, download_url):
        """
        Process a single STIG document for download
        
        Args:
            doc_name (str): Document name
            upload_date (str): Upload date
            download_url (str): Download URL
            
        Returns:
            str: Status ('downloaded', 'skipped', 'failed')
        """
        # Check if we should skip this download
        if self.should_skip_download(doc_name, upload_date):
            self.skipped_count += 1
            self.skipped_documents.append({
                'name': doc_name,
                'upload_date': upload_date,
                'reason': 'Directory already exists'
            })
            return 'skipped'
        
        # Sanitize directory and file names
        sanitized_doc_name = self.sanitize_directory_name(doc_name)
        filename = self.get_filename_from_url(download_url)
        
        # Create full path
        doc_dir = self.output_dir / sanitized_doc_name / upload_date
        file_path = doc_dir / filename
        
        # Download the file
        if self.download_file(download_url, file_path):
            self.downloaded_count += 1
            self.downloaded_documents.append({
                'name': doc_name,
                'upload_date': upload_date,
                'file_path': str(file_path),
                'file_size': file_path.stat().st_size
            })
            return 'downloaded'
        else:
            self.failed_count += 1
            self.failed_documents.append({
                'name': doc_name,
                'upload_date': upload_date,
                'download_url': download_url,
                'reason': 'Download failed'
            })
            return 'failed'
    
    def read_csv_file(self, csv_file):
        """
        Read and validate CSV file
        
        Args:
            csv_file (str): Path to CSV file
            
        Returns:
            list: List of document dictionaries
        """
        documents = []
        csv_path = Path(csv_file)
        
        if not csv_path.exists():
            logger.error(f"CSV file not found: {csv_file}")
            return documents
        
        try:
            with open(csv_path, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                # Validate expected columns
                expected_columns = {'name', 'upload_date', 'download_url'}
                if not expected_columns.issubset(reader.fieldnames):
                    logger.error(f"CSV file missing required columns. Expected: {expected_columns}, Found: {reader.fieldnames}")
                    return documents
                
                for row_num, row in enumerate(reader, start=2):  # Start at 2 to account for header
                    # Validate required fields
                    if not all(row.get(col, '').strip() for col in expected_columns):
                        logger.warning(f"Row {row_num}: Missing required data, skipping")
                        continue
                    
                    documents.append({
                        'name': row['name'].strip(),
                        'upload_date': row['upload_date'].strip(),
                        'download_url': row['download_url'].strip()
                    })
            
            logger.info(f"Read {len(documents)} documents from {csv_file}")
            return documents
            
        except Exception as e:
            logger.error(f"Error reading CSV file {csv_file}: {e}")
            return documents
    
    def print_summary(self):
        """Print a summary of the download operation"""
        print("\n" + "="*60)
        print("STIG DOWNLOAD SUMMARY")
        print("="*60)
        print(f"Total documents processed: {self.total_documents}")
        print(f"Successfully downloaded: {self.downloaded_count}")
        print(f"Skipped (already exists): {self.skipped_count}")
        print(f"Failed downloads: {self.failed_count}")
        print(f"Output directory: {self.output_dir.absolute()}")
        
        if self.downloaded_documents:
            print(f"\nNEW STIGS DOWNLOADED ({len(self.downloaded_documents)}):")
            print("-" * 40)
            for doc in self.downloaded_documents:
                file_size_mb = doc['file_size'] / (1024 * 1024)
                print(f"• {doc['name']}")
                print(f"  Date: {doc['upload_date']}")
                print(f"  Size: {file_size_mb:.1f} MB")
                print(f"  Path: {doc['file_path']}")
                print()
        
        if self.failed_documents:
            print(f"\nFAILED DOWNLOADS ({len(self.failed_documents)}):")
            print("-" * 40)
            for doc in self.failed_documents:
                print(f"• {doc['name']} ({doc['upload_date']})")
                print(f"  Reason: {doc['reason']}")
                print(f"  URL: {doc['download_url']}")
                print()
        
        if self.skipped_documents:
            print(f"\nSKIPPED DOWNLOADS ({len(self.skipped_documents)}):")
            print("-" * 40)
            for doc in self.skipped_documents:
                print(f"• {doc['name']} ({doc['upload_date']})")
                print(f"  Reason: {doc['reason']}")
                print()
    
    def run(self, csv_file):
        """
        Main execution method
        
        Args:
            csv_file (str): Path to CSV file from stig_scraper.py
        """
        logger.info("Starting STIG downloader")
        
        # Setup HTTP session
        self.setup_session()
        
        try:
            # Read CSV file
            documents = self.read_csv_file(csv_file)
            
            if not documents:
                print("No documents to download. Please check your CSV file.")
                return
            
            self.total_documents = len(documents)
            
            # Process each document
            for i, doc in enumerate(documents, 1):
                print(f"\nProcessing {i}/{self.total_documents}: {doc['name']}")
                status = self.process_document(doc['name'], doc['upload_date'], doc['download_url'])
                print(f"Status: {status}")
            
            # Print summary
            self.print_summary()
            
        except KeyboardInterrupt:
            print("\nDownload interrupted by user")
            logger.info("Download interrupted by user")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            print(f"An error occurred: {e}")
        finally:
            # Always cleanup
            self.cleanup_session()

def main():
    parser = argparse.ArgumentParser(description='Download STIG documents from CSV output')
    parser.add_argument('csv_file', help='CSV file path from stig_scraper.py')
    parser.add_argument('-o', '--output-dir', default='stig_downloads',
                        help='Output directory for downloads (default: stig_downloads)')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Enable verbose logging')
    parser.add_argument('--no-ssl-verify', action='store_true',
                        help='Disable SSL certificate verification (use with caution)')
    parser.add_argument('--chunk-size', type=int, default=8192,
                        help='Download chunk size in bytes (default: 8192)')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Validate CSV file exists
    if not os.path.exists(args.csv_file):
        print(f"Error: CSV file '{args.csv_file}' not found")
        sys.exit(1)
    
    downloader = STIGDownloader(
        output_dir=args.output_dir,
        verify_ssl=not args.no_ssl_verify,
        chunk_size=args.chunk_size
    )
    
    downloader.run(args.csv_file)

if __name__ == "__main__":
    main()

