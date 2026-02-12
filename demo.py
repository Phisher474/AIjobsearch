import subprocess
import sys
import webbrowser
import time
import os

def start_demo():
    print("========================================")
    print("   AI Job Search Engine - Demo Mode     ")
    print("========================================")
    
    # Check if jobs.jsonl exists
    if not os.path.exists('jobs.jsonl'):
        print("Data file 'jobs.jsonl' not found.")
        print("Please run 'python download_data.py' first to fetch the dataset.")
        return

    print("\nStarting the local server...")
    
    try:
        # Start server.py in a subprocess
        process = subprocess.Popen([sys.executable, 'server.py'])
        
        # Give the server a moment to start
        time.sleep(2)
        
        url = "http://localhost:8000"
        print(f"\nServer is running at: {url}")
        print("Opening your browser now...")
        
        webbrowser.open(url)
        
        print("\nPress Ctrl+C to stop the server.")
        
        # Wait for the process to finish (keep the script alive)
        process.wait()
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        process.terminate()
    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    start_demo()
