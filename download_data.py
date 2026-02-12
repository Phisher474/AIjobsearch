import urllib.request
import urllib.parse
import http.cookiejar
import re

def download_file_from_google_drive(id, destination):
    URL = "https://docs.google.com/uc?export=download"
    
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    urllib.request.install_opener(opener)
    
    # Initial request
    req = urllib.request.Request(f"{URL}&id={id}", headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        content = response.read().decode('utf-8', errors='ignore')
        
        # Look for the confirmation token and other params in the HTML
        params = {'id': id, 'export': 'download'}
        
        # Extract confirm token
        confirm_match = re.search(r'name="confirm" value="([^"]+)"', content)
        if confirm_match:
            params['confirm'] = confirm_match.group(1)
        else:
            # Try alternative regex
            confirm_match = re.search(r'confirm=([0-9A-Za-z_]+)', content)
            if confirm_match:
                params['confirm'] = confirm_match.group(1)
        
        # Extract uuid if present
        uuid_match = re.search(r'name="uuid" value="([^"]+)"', content)
        if uuid_match:
            params['uuid'] = uuid_match.group(1)
            
    if 'confirm' in params:
        query = urllib.parse.urlencode(params)
        full_url = f"https://drive.usercontent.google.com/download?{query}"
    else:
        full_url = f"{URL}&id={id}"
        
    print(f"Downloading sample from {full_url}...")
    try:
        lines_count = 0
        MAX_LINES = 5000 # Download 5,000 lines for high-precision variety
        req = urllib.request.Request(full_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response, open(destination, "w", encoding='utf-8') as f:
            for line in response:
                decoded_line = line.decode('utf-8', errors='ignore')
                f.write(decoded_line)
                lines_count += 1
                if lines_count % 100 == 0:
                    print(".", end="", flush=True)
                if lines_count >= MAX_LINES:
                    break
            print(f"\nDownload complete. Captured {lines_count} lines.")
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    file_id = '1RRVWYAvfb4hUus1hUDY1nPQUJGqpiBiq'
    destination = 'jobs.jsonl'
    download_file_from_google_drive(file_id, destination)
