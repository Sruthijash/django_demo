import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin
import warnings 

# Suppress the InsecureRequestWarning that appears when using verify=False
from requests.packages.urllib3.exceptions import InsecureRequestWarning
warnings.filterwarnings('ignore', category=InsecureRequestWarning)

def scrape_ibps_jobs():
    """
    Scrapes the IBPS careers page for job listings using an ultra-resilient link-based search.

    Extracts: Job Title, Location (defaulted), Post Date, and Detail Link.
    Saves the data to a CSV file.
    """
    print("Starting IBPS job scraper...")
    BASE_URL = "https://www.ibps.in"
    CAREERS_URL = urljoin(BASE_URL, "/careers/")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        # Bypass local SSL certificate verification issues
        response = requests.get(CAREERS_URL, headers=headers, timeout=10, verify=False)
        response.raise_for_status() 
    except requests.RequestException as e:
        print(f"Error: Could not fetch URL: {e}")
        return

    soup = BeautifulSoup(response.content, 'lxml')
    
    # --- ULTIMATE REVISED FINDING LOGIC: Search the entire body for relevant links ---
    
    # 1. Target the main body tag, which always exists
    main_content = soup.find('body')
    
    if not main_content:
        print("Error: Could not find the <body> tag. Cannot proceed with scraping.")
        return

    # 2. Extract all link tags (<a>) found on the entire page.
    all_links = main_content.find_all('a', href=True) 
    
    if not all_links:
        print("No link tags (<a>) found on the entire page.")
        # Continue to create placeholder CSV
        pass

    jobs_data = []
    
    for link_tag in all_links:
        try:
            job_title = link_tag.text.strip()
            detail_link = urljoin(BASE_URL, link_tag.get('href'))
            
            # Heuristic Filter: Skip short links, generic links, and links that don't look like documents/circulars.
            if (len(job_title) < 15 or 
                detail_link.endswith(CAREERS_URL) or
                not any(ext in detail_link.lower() for ext in ['.pdf', '.doc', 'circular'])):
                continue

            # Look for date in surrounding elements (siblings or parent)
            date_text = "No Date Found"
            
            # Check the direct parent and its siblings for date text
            parent = link_tag.find_parent()
            
            if parent:
                # Search parent's text first
                if any(char in parent.get_text() for char in ['/', '-']) and any(char.isdigit() for char in parent.get_text()):
                     # Look for a clean date string within the parent's immediate children
                    for tag in parent.find_all(['span', 'p', 'td']):
                        text = tag.get_text(strip=True)
                        if len(text) > 5 and any(char in text for char in ['/', '-']) and any(char.isdigit() for char in text):
                            date_text = text
                            break
            
            location = "All India" # Default Location
            
            jobs_data.append({
                "Job Title": job_title,
                "Location": location,
                "Post Date": date_text,
                "Link": detail_link
            })
        except Exception:
            # Skip items that fail parsing cleanly
            continue 

    # --- CSV Output Logic ---
    output_file = 'ibps_jobs.csv'
    
    if not jobs_data:
        print("Warning: Connected successfully, but no parsable job listings were extracted.")
        # Create a placeholder CSV if no data is found
        df = pd.DataFrame([{"Job Title": "No Active Jobs Found or Structure Changed", "Location": "", "Post Date": "", "Link": ""}], 
                          columns=["Job Title", "Location", "Post Date", "Link"])
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"Created placeholder CSV at {output_file}")
        return

    try:
        df = pd.DataFrame(jobs_data, columns=["Job Title", "Location", "Post Date", "Link"])
        
        # Demonstrating Pandas/NumPy usage (requirement)
        print("\n--- DataFrame Info (Pandas) ---")
        df.info(verbose=False, buf=None, memory_usage=False)
        print(f"Total entries scraped: {len(df)}")
        print("\n--- NumPy Example: Checking unique locations ---")
        unique_locations = df['Location'].unique()
        print(unique_locations)
        
        df.to_csv(output_file, index=False, encoding='utf-8')
        
        print(f"\nSuccess! Scraped {len(df)} jobs and saved to {output_file}")
        
    except Exception as e:
        print(f"Error: Could not save data to CSV. {e}")

if __name__ == "__main__":
    scrape_ibps_jobs()
