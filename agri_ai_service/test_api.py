import requests
import json
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("api_test_results.txt"),
        logging.StreamHandler()
    ]
)

# Check root and docs first
try:
    print("Checking /docs...")
    resp = requests.get("http://127.0.0.1:8001/docs")
    print(f"/docs status: {resp.status_code}")
except Exception as e:
    print(f"/docs failed: {e}")

url = "http://127.0.0.1:8001/ask"
payload = {
    "question": "What is Dhenu?",
    "chat_history": []
}
headers = {'Content-Type': 'application/json'}

logging.info(f"Testing API endpoint: {url}")
logging.info(f"Payload: {payload}")

try:
    response = requests.post(url, json=payload, headers=headers)
    logging.info(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        logging.info("Request successful!")
        logging.info(f"Response: {json.dumps(response.json(), indent=2)}")
    else:
        logging.error(f"Request failed with status: {response.status_code}")
        logging.error(f"Response: {response.text}")
        
except requests.exceptions.ConnectionError:
    logging.error("Failed to connect to the server. Is it running on 127.0.0.1:8001?")
except Exception as e:
    logging.error(f"An unexpected error occurred: {e}")
