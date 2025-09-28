import requests
import json
import logging
from datetime import datetime

# ----------------- Load Config -----------------
with open("config.json", "r") as f:
    config = json.load(f)

API_KEY = config["api_key"]
DOMAINS = config["domains"]
LOG_FILE = config.get("log_file", "ddns_update.log")
BASE_URL = "https://api.dynu.com/v2"

headers = {
    "Api-Key": f"{API_KEY}",
    "Content-Type": "application/json"
}

# ----------------- Logging Setup -----------------
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# ----------------- Get Public IP -----------------
def get_public_ip():
    try:
        ip = requests.get("https://api.ipify.org", timeout=5).text.strip()
        return ip
    except Exception as e:
        logging.error(f"Failed to fetch public IP: {e}")
        return None

# ----------------- Update Domain -----------------
def update_domain(dns_id, name, ip):
    url = f"{BASE_URL}/dns/{dns_id}"
    payload = {
        "name": name,
        "ipv4Address": ip
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        logging.info(f"Response - {response.json()}")
        if response.status_code == 200:
            logging.info(f"SUCCESS - {name} updated to {ip}")
            return True
        else:
            logging.error(f"FAILED - {name} update to {ip}, Status: {response.status_code}, Response: {response.text}")
            return False
    except Exception as e:
        logging.error(f"ERROR - {name} update failed: {e}")
        return False

# ----------------- Main Script -----------------
def main():
    public_ip = get_public_ip()
    if not public_ip:
        print("❌ Could not fetch public IP. Exiting.")
        return

    print(f"🌍 Current Public IP: {public_ip}")
    success_count, fail_count = 0, 0

    for domain in DOMAINS:
        dns_id = domain["dnsId"]
        name = domain["name"]

        if update_domain(dns_id, name, public_ip):
            success_count += 1
        else:
            fail_count += 1

    # Summary
    print("\n===== DDNS Update Summary =====")
    print(f"✅ Success: {success_count}")
    print(f"❌ Failed : {fail_count}")
    logging.info(f"Summary: {success_count} success, {fail_count} failed")

if __name__ == "__main__":
    main()
