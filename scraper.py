import requests
from bs4 import BeautifulSoup
import os
from db import get_db_connection
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def scrape_berlin_apartments():
    print("Starting scrape of WG-Gesucht...")
    
    # 1. Target URL: WG-Gesucht Berlin Apartments
    URL = "https://www.wg-gesucht.de/wohnungen-in-Berlin.8.2.1.0.html"
    
    # 2. Headers (Crucial for not getting blocked)
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    # 3. Fetch the page
    try:
        response = requests.get(URL, headers=HEADERS)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching page: {e}")
        return

    # 4. Parse HTML
    soup = BeautifulSoup(response.text, 'html.parser')

    # 5. Find all listing cards
    # WG-Gesucht uses the class 'wgg_card' for listings
    listings = soup.find_all('div', class_='wgg_card')

    if not listings:
        print("No listings found. The website structure might have changed or we were blocked.")
        return

    print(f"Found {len(listings)} potential listings. Processing...")

    # 6. Connect to Database
    conn = get_db_connection()
    cur = conn.cursor()

    # 7. Extract Data
    count_new = 0
    for listing in listings:
        try:
            # Skip "HousingAnywhere" ads (they have this specific class)
            if 'housinganywhere_ad' in listing.get('class', []):
                continue

            # -- Extract Title --
            title_element = listing.find('h3', class_='truncate_title')
            title = title_element.text.strip() if title_element else "No Title"

            # -- Extract URL --
            # Try finding the 'detailansicht' link first
            link_element = listing.find('a', class_='detailansicht')
            if link_element and link_element.get('href'):
                url_path = link_element['href']
            elif title_element and title_element.find('a'):
                url_path = title_element.find('a')['href']
            else:
                continue # Skip if no URL found
            
            full_url = "https://www.wg-gesucht.de" + url_path

            # -- Extract Price, Size, Address --
            # These are usually in a 'middle' div, separated by pipes | 
            # Example text: " 500€ | 30m² | 2 Zimmer | Berlin Mitte "
            detail_row = listing.find('div', class_='middle')
            if detail_row:
                raw_text = detail_row.text.strip()
                parts = [p.strip() for p in raw_text.split('|')]
                
                # Safely get parts (sometimes size/price order varies, but this is a good standard)
                price = parts[0] if len(parts) > 0 else "N/A"
                size = parts[1] if len(parts) > 1 else "N/A"
                address = parts[2] if len(parts) > 2 else "Berlin"
            else:
                price, size, address = "N/A", "N/A", "Berlin"

            # 8. Insert into Database
            insert_query = """
            INSERT IGNORE INTO apartments (title, price, size, address, url)
            VALUES (%s, %s, %s, %s, %s);
            """
            cur.execute(insert_query, (title, price, size, address, full_url))
            
            # Check if a row was actually inserted (returns 1 if inserted, 0 if ignored)
            if cur.rowcount > 0:
                count_new += 1

        except Exception as e:
            # print(f"Skipped one listing: {e}")
            continue

    # 9. Save and Close
    conn.commit()
    cur.close()
    conn.close()
    
    print(f"Scraping complete! Added {count_new} new apartments to the database.")

if __name__ == '__main__':
    scrape_berlin_apartments()