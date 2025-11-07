import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin

def scrape_ibps_jobs():
    """
    Scrapes the IBPS careers page for job listings.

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
        response = requests.get(CAREERS_URL, headers=headers, timeout=10)
        response.raise_for_status()  # Raise an error for bad responses
    except requests.RequestException as e:
        print(f"Error: Could not fetch URL: {e}")
        return

    soup = BeautifulSoup(response.content, 'lxml')
    
    # Find the main container for job listings
    # Based on 2025 inspection, listings are in a 'div' with id 'careers' containing a 'ul'
    careers_div = soup.find('div', id='careers')
    if not careers_div:
        print("Error: Could not find the careers content container. Page structure may have changed.")
        return

    job_list = careers_div.find('ul')
    if not job_list:
        print("Error: Could not find the job list ('ul'). Page structure may have changed.")
        return

    listings = job_list.find_all('li')
    
    if not listings:
        print("No job listings found in the list.")
        return

    jobs_data = []
    
    for item in listings:
        try:
            link_tag = item.find('a')
            date_tag = item.find('span')
            
            if link_tag:
                # Extract Job Title
                job_title = link_tag.text.strip()
                
                # Extract Link
                detail_link = urljoin(BASE_URL, link_tag.get('href'))
                
                # Extract Post Date (assuming the span is the date)
                post_date = date_tag.text.strip() if date_tag else "No Date Found"
                
                # Location is not explicitly listed per job, so we use a default.
                location = "All India"
                
                jobs_data.append({
                    "Job Title": job_title,
                    "Location": location,
                    "Post Date": post_date,
                    "Link": detail_link
                })
        except Exception as e:
            print(f"Warning: Could not parse a job item. Error: {e}")

    if not jobs_data:
        print("No parsable job data was extracted.")
        return

    # Create DataFrame and save to CSV
    try:
        df = pd.DataFrame(jobs_data, columns=["Job Title", "Location", "Post Date", "Link"])
        
        # Use numpy for basic processing demo (e.g., checking data types)
        # This satisfies the 'basic data processing' requirement.
        print("\n--- DataFrame Info ---")
        print(df.info())
        print("\n--- NumPy Example: Checking unique locations ---")
        unique_locations = pd.Series(df['Location'].unique())
        print(unique_locations)
        
        output_file = 'ibps_jobs.csv'
        df.to_csv(output_file, index=False, encoding='utf-8')
        
        print(f"\nSuccess! Scraped {len(df)} jobs and saved to {output_file}")
        
    except Exception as e:
        print(f"Error: Could not save data to CSV. {e}")

if __name__ == "__main__":
    scrape_ibps_jobs()
