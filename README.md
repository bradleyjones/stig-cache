# 🛡️ STIG Cache - DISA STIG Document Management Tool

```
╔═══════════════════════════════════════════════════════════════════════════════════╗
║                                                                                   ║
║    ███████╗████████╗██╗ ██████╗       ██████╗ █████╗  ██████╗██╗  ██╗███████╗     ║
║    ██╔════╝╚══██╔══╝██║██╔════╝      ██╔════╝██╔══██╗██╔════╝██║  ██║██╔════╝     ║
║    ███████╗   ██║   ██║██║  ███╗     ██║     ███████║██║     ███████║█████╗       ║
║    ╚════██║   ██║   ██║██║   ██║     ██║     ██╔══██║██║     ██╔══██║██╔══╝       ║
║    ███████║   ██║   ██║╚██████╔╝     ╚██████╗██║  ██║╚██████╗██║  ██║███████╗     ║
║    ╚══════╝   ╚═╝   ╚═╝ ╚═════╝       ╚═════╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝     ║
║                                                                                   ║
║                        🚀 Entirely Vibe Coded 🚀                                  ║
║                    No formal planning, just pure intuition                        ║
║                                                                                   ║
╚═══════════════════════════════════════════════════════════════════════════════════╝
```

<div align="center">

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Selenium](https://img.shields.io/badge/Selenium-WebDriver-green.svg)](https://selenium-python.readthedocs.io/)
[![Vibe Level](https://img.shields.io/badge/Vibe%20Level-Maximum-ff69b4.svg)](https://github.com/yourusername/stig-cache)

**A comprehensive toolchain for creating and maintaining a local cache of DISA STIG documents**

</div>

---

## 📋 Table of Contents

- [🎯 Overview](#-overview)
- [✨ Features](#-features)
- [🚀 Quick Start](#-quick-start)
- [📦 Installation](#-installation)
- [🔧 Usage](#-usage)
- [📁 Project Structure](#-project-structure)
- [🛠️ Troubleshooting](#️-troubleshooting)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)

---

## 🎯 Overview

STIG Cache is a two-part Python toolchain designed to automate the process of discovering, downloading, and organizing Security Technical Implementation Guides (STIGs) from the Defense Information Systems Agency (DISA) website. Built with pure intuition and caffeinated creativity, this tool helps security professionals maintain an up-to-date local repository of STIG documents.

### 🔄 Two-Step Process

1. **🕷️ Scraping Phase**: `stig_scraper.py` discovers available STIG documents
2. **⬇️ Download Phase**: `stig_downloader.py` downloads and organizes the documents

---

## ✨ Features

### 🕷️ STIG Scraper (`stig_scraper.py`)
- **Dynamic Content Handling**: Uses Selenium WebDriver to handle JavaScript-heavy pages
- **Comprehensive Discovery**: Extracts document names, upload dates, and download URLs
- **CSV Export**: Saves results in a structured CSV format for further processing
- **Robust Error Handling**: Gracefully handles network issues and page changes

### ⬇️ STIG Downloader (`stig_downloader.py`)
- **Smart Organization**: Creates structured directories (`document_name/upload_date/file`)
- **Intelligent Skipping**: Avoids re-downloading existing documents
- **Progress Tracking**: Real-time download progress for large files
- **Comprehensive Reporting**: Detailed summary of downloads, skips, and failures
- **Resume Capability**: Can be run multiple times to catch new documents

### 🎨 User Experience
- **Beautiful CLI**: Intuitive command-line interfaces with helpful options
- **Verbose Logging**: Optional detailed logging for troubleshooting
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Flexible Configuration**: Customizable output directories and download settings

---

## 🚀 Quick Start

```bash
# 1. Clone and setup
git clone https://github.com/yourusername/stig-cache.git
cd stig-cache
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Scrape available STIG documents
python stig_scraper.py -o stig_documents.csv

# 3. Download all discovered STIGs
python stig_downloader.py stig_documents.csv -o ./stig_cache

# 4. Enjoy your organized STIG library! 🎉
```

---

## 📦 Installation

### Prerequisites
- **Python 3.8+** 🐍
- **Chrome Browser** (for Selenium WebDriver)
- **Internet Connection** (obviously! 🌐)

### Step-by-Step Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/stig-cache.git
   cd stig-cache
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Activate on macOS/Linux
   source venv/bin/activate
   
   # Activate on Windows
   venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Installation**
   ```bash
   python stig_scraper.py --help
   python stig_downloader.py --help
   ```

---

## 🔧 Usage

### 🕷️ Phase 1: Discover STIG Documents

The scraper discovers all available STIG documents from the DISA website and saves them to a CSV file.

```bash
# Basic usage
python stig_scraper.py

# Custom output file
python stig_scraper.py -o my_stig_list.csv

# Verbose logging for troubleshooting
python stig_scraper.py -v

# Disable SSL verification (if needed)
python stig_scraper.py --no-ssl-verify
```

**Output**: A CSV file with columns: `name`, `upload_date`, `download_url`

### ⬇️ Phase 2: Download STIG Documents

The downloader reads the CSV file and downloads all documents to an organized directory structure.

```bash
# Basic usage
python stig_downloader.py stig_documents.csv

# Custom download directory
python stig_downloader.py stig_documents.csv -o /path/to/stig/library

# Verbose logging
python stig_downloader.py stig_documents.csv -v

# Custom chunk size for downloads
python stig_downloader.py stig_documents.csv --chunk-size 16384
```

### 📁 Directory Structure

Downloads are organized as follows:
```
stig_downloads/
├── Application Security and Development STIG/
│   └── 2024-01-15/
│       └── U_Application_Security_and_Development_STIG_V5R3.zip
├── Windows 10 STIG/
│   ├── 2024-02-20/
│   │   └── U_MS_Windows_10_STIG_V2R8.zip
│   └── 2024-03-15/
│       └── U_MS_Windows_10_STIG_V2R9.zip
└── Red Hat Enterprise Linux 8 STIG/
    └── 2024-03-10/
        └── U_RHEL_8_STIG_V1R13.zip
```

### 🔄 Automated Updates

Set up a cron job or scheduled task to keep your STIG cache current:

```bash
# Example cron job (runs daily at 2 AM)
0 2 * * * cd /path/to/stig-cache && source venv/bin/activate && python stig_scraper.py && python stig_downloader.py stig_documents.csv
```

---

## 📁 Project Structure

```
stig-cache/
├── 📄 README.md              # This beautiful documentation
├── 🕷️ stig_scraper.py        # STIG discovery tool
├── ⬇️ stig_downloader.py      # STIG download tool
├── 📋 requirements.txt       # Python dependencies
├── 🐍 venv/                  # Virtual environment
└── 📊 stig_documents.csv     # Generated STIG list (after running scraper)
```

---

## 🛠️ Troubleshooting

### Common Issues

#### 🚫 Chrome WebDriver Issues
**Problem**: `WebDriverException: 'chromedriver' executable needs to be in PATH`

**Solution**: 
```bash
# Install ChromeDriver using package manager
# macOS
brew install chromedriver

# Ubuntu/Debian
sudo apt-get install chromium-chromedriver

# Or download manually from https://chromedriver.chromium.org/
```

#### 🌐 SSL Certificate Errors
**Problem**: SSL certificate verification failures

**Solution**: 
```bash
# Temporarily disable SSL verification
python stig_scraper.py --no-ssl-verify
python stig_downloader.py input.csv --no-ssl-verify
```

#### 📡 Network Timeouts
**Problem**: Downloads failing due to slow connections

**Solution**:
```bash
# Reduce chunk size for better reliability
python stig_downloader.py input.csv --chunk-size 4096

# Enable verbose logging to monitor progress
python stig_downloader.py input.csv -v
```

#### 🔒 Access Denied Errors
**Problem**: Permission denied when creating directories

**Solution**:
```bash
# Use a directory with write permissions
python stig_downloader.py input.csv -o ~/Documents/stig_cache

# Or create the directory first
mkdir -p /path/to/stig_cache
chmod 755 /path/to/stig_cache
```

### 📝 Logging

Both tools support verbose logging:

```bash
# Enable detailed logging
python stig_scraper.py -v
python stig_downloader.py input.csv -v

# Redirect logs to file
python stig_scraper.py -v 2>&1 | tee scraper.log
python stig_downloader.py input.csv -v 2>&1 | tee downloader.log
```

---

## 🤝 Contributing

This project was entirely **vibe coded** - no formal planning, just pure intuition and caffeine! If you'd like to contribute to the vibe:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Code** with maximum vibes 🌟
4. **Commit** your changes (`git commit -m 'Add some amazing feature'`)
5. **Push** to the branch (`git push origin feature/amazing-feature`)
6. **Open** a Pull Request

### 🎯 Contribution Guidelines

- **Maintain the vibe**: Keep the code intuitive and well-commented
- **Test your changes**: Ensure both tools work together seamlessly
- **Document new features**: Update this README if you add functionality
- **Follow Python conventions**: PEP 8 style guidelines

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Made with ❤️, ☕, and pure vibes**

*If this tool helps you manage STIG documents more efficiently, give it a ⭐!*

---

### 🔗 Useful Links

- [DISA STIG Downloads](https://www.cyber.mil/stigs/downloads/) - Official STIG repository
- [Selenium Documentation](https://selenium-python.readthedocs.io/) - WebDriver documentation
- [Python Requests](https://docs.python-requests.org/) - HTTP library documentation

</div>

