
import requests
import time

def check_server():
    try:
        print("Checking root...")
        resp = requests.get("http://127.0.0.1:8080/")
        print(f"Root status: {resp.status_code}")
        
        print("Checking status API...")
        resp = requests.get("http://127.0.0.1:8080/api/status")
        print(f"API status: {resp.status_code}")
        print(f"API content: {resp.json()}")
        
    except Exception as e:
        print(f"Server check failed: {e}")

if __name__ == "__main__":
    check_server()
