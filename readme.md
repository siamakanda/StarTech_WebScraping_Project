# StarTech Web Scraping Project

This project contains a Python script to scrape product information from the StarTech website (startech.com.bd).

## Description

The script performs the following actions:
- Fetches all product links from the "desktops" category on startech.com.bd.
- For each product, it extracts the following details:
    - Name
    - Price
    - Stock Status
    - Product Code
    - Brand
    - Specifications
- Saves the collected data into a `product_info.csv` file.

## Dependencies

The script requires the following Python libraries:

- `requests`
- `beautifulsoup4`
- `pandas`

## How to Run

1. **Install dependencies:**
   ```bash
   pip install requests beautifulsoup4 pandas
   ```

2. **Execute the script:**
   ```bash
   python main.py
   ```

The script will create a `product_info.csv` file in the same directory with the scraped data.
