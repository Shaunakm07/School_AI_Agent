import requests
import os
from urllib.parse import urlparse
import time

def download_file(url, download_path):
    """Download a file from URL to the specified path"""
    try:
        print(f"Downloading: {url}")
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(download_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)
        
        print(f"Successfully downloaded: {download_path}")
        return True
    except Exception as e:
        print(f"Error downloading {url}: {str(e)}")
        return False

def main():
    # Create data/biology directory if it doesn't exist
    data_dir = "../data/biology"
    os.makedirs(data_dir, exist_ok=True)
    
    file_list = []
    years_list_1 = ["2025", "2024", "2023", "2022", "2021", "2020", "1999", "1998", "1997", "1996"]
    years_list_2 = ["2018", "2017", "2016", "2015", "2014", "2013", "2012", "2011", "2010", "2009", "2008", "2007"]

    for year in years_list_1:
        url = f"https://www.examinations.ie/archive/exampapers/{year}/LC025ALP038EV.pdf"
        file_list.append(url)

        url_2 = f"https://www.examinations.ie/archive/exampapers/{year}/LC025ALP040EV.pdf"
        file_list.append(url_2)
        
    for year in years_list_2:
        url = f"https://www.examinations.ie/archive/exampapers/{year}/LC025ALP000EV.pdf"
        file_list.append(url)

    print(f"Found {len(file_list)} files to download")
    print("Starting downloads...")
    
    successful_downloads = 0
    failed_downloads = 0
    
    for i, url in enumerate(file_list, 1):
        # Extract filename from URL
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        # Create a more descriptive filename with year
        year = url.split('/')[-2]  # Extract year from URL
        if 'LC025ALP038EV' in url:
            filename = f"biology_higher_{year}.pdf"
        elif 'LC025ALP040EV' in url:
            filename = f"biology_ordinary_{year}.pdf"
        else:
            filename = f"biology_{year}.pdf"
        
        download_path = os.path.join(data_dir, filename)
        
        # Skip if file already exists
        if os.path.exists(download_path):
            print(f"File already exists, skipping: {filename}")
            successful_downloads += 1
            continue
        
        if download_file(url, download_path):
            successful_downloads += 1
        else:
            failed_downloads += 1
        
        # Add a small delay to be respectful to the server
        time.sleep(1)
        
        print(f"Progress: {i}/{len(file_list)} files processed")
    
    print(f"\nDownload complete!")
    print(f"Successful downloads: {successful_downloads}")
    print(f"Failed downloads: {failed_downloads}")
    print(f"Files saved to: {os.path.abspath(data_dir)}")

if __name__ == "__main__":
    main()