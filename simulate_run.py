
import requests
import time
import os

def run_simulation():
    url = "http://127.0.0.1:8080"
    source = os.getcwd() # Scan current dir
    dest = os.path.join(os.getcwd(), "test_output")
    
    print(f"Starting simulation with Source: {source}")
    
    payload = {
        "source_dir": source,
        "destination_dir": dest,
        "dry_run": True
    }
    
    try:
        # Start
        resp = requests.post(f"{url}/api/start", json=payload)
        print(f"Start response: {resp.status_code} - {resp.json()}")
        
        if resp.status_code != 200:
            return

        # Poll
        for _ in range(10):
            time.sleep(1)
            resp = requests.get(f"{url}/api/status")
            data = resp.json()
            print(f"Status: {data['status']} | Found: {data['total_found']} | Processed: {data['processed_count']}")
            
            if data['status'] in ['completed', 'error']:
                break
                
    except Exception as e:
        print(f"Simulation failed: {e}")

if __name__ == "__main__":
    run_simulation()
