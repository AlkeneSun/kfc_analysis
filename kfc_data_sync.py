import requests
import json
import time
import random
import argparse
import sys
import math
import os
import pandas as pd

def bd09_to_gcj02(bd_lon, bd_lat):
    x_pi = 3.14159265358979324 * 3000.0 / 180.0
    x = bd_lon - 0.0065
    y = bd_lat - 0.006
    z = math.sqrt(x * x + y * y) - 0.00002 * math.sin(y * x_pi)
    theta = math.atan2(y, x) - 0.000003 * math.cos(x * x_pi)
    gg_lng = z * math.cos(theta)
    gg_lat = z * math.sin(theta)
    return gg_lng, gg_lat

def _extract_cities(node, target_name, results):
    if isinstance(node, dict):
        # check if this is a city node
        if 'cityNameZh' in node and 'gbCityCode' in node:
            if target_name in node['cityNameZh'] or node['cityNameZh'] in target_name:
                results.append(node)
        for val in node.values():
            _extract_cities(val, target_name, results)
    elif isinstance(node, list):
        for item in node:
            _extract_cities(item, target_name, results)

def get_city_profile(city_name):
    # Retrieve dynamic KFC LBS city map properties
    print(f"Resolving dynamic LBS attributes for city: {city_name}...")
    headers = {
        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
        'Platform': 'H5',
        'Referer': 'https://kfc.98kaquan.com/'
    }
    url = "https://kfc.api.98kaquan.com/data/getCity"
    
    try:
        response = requests.get(url, headers=headers, timeout=12)
        if response.status_code == 200:
            data = response.json()
            results = []
            _extract_cities(data.get('data', {}), city_name, results)
            
            if results:
                # Return the best matched payload
                match = results[0]
                return {
                    "gbCityCode": match.get("gbCityCode", ""),
                    "gbLatitude": match.get("latitude", 0),
                    "gbLongitude": match.get("longitude", 0)
                }
    except Exception as e:
        print(f"Failed to fetch KFC city attributes: {e}")
    return None

def fetch_store_data(city_profile, city_name):
    url = 'https://kfc.api.98kaquan.com/data/getStore'
    headers = {
        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
        'Platform': 'H5',
        'Referer': 'https://kfc.98kaquan.com/',
        'Content-Type': 'application/json'
    }
    
    all_stores = []
    seen_ids = set()
    page = 1
    page_size = 50
    consecutive_errors = 0
    max_errors = 3

    print(f"-> Starting extraction loop for '{city_name}' using LBS Base {city_profile}. Rate limit sequence ENGAGED.")

    while True:
        payload = {
            "gbCityCode": city_profile["gbCityCode"],
            "gbLatitude": str(city_profile["gbLatitude"]),
            "gbLongitude": str(city_profile["gbLongitude"]),
            "page": page,
            "keyword": "",
            "latitude": 0,
            "longitude": 0,
            "isCur": 1
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=12)
            status = response.status_code
            
            if status == 500 or status == 403:
                consecutive_errors += 1
                print(f"   [WAF ALERT] Caught HTTP {status} on page {page}. Consecutive errors: {consecutive_errors}/{max_errors}")
                if consecutive_errors >= max_errors:
                    print("   [FATAL] Maximum backoff reached. Ending extraction gracefully to protect IP.")
                    break
                
                backoff_time = random.uniform(15, 30) * consecutive_errors
                print(f"   [BACKOFF] Sleeping for {backoff_time:.2f} seconds before retry...")
                time.sleep(backoff_time)
                continue
            
            if status != 200:
                print(f"   [ERROR] Unexpected status {status} on page {page}. Aborting.")
                break
                
            resp_data = response.json()
            api_code = resp_data.get("code")
            if api_code is None: api_code = resp_data.get("status")
            
            if api_code not in [200, 1, 0, "0", "200", "1"]:
                print(f"   [API ERROR] Returned logic status {api_code} on page {page}. Raw response: {resp_data}")
                break
            
            data_block = resp_data.get("data", {})
            stores = data_block.get("records", [])
            total_pages = data_block.get("pages", 1)
            consecutive_errors = 0
            
            if not stores:
                print(f"-> Extraction complete. Page {page} returned empty list.")
                break
            
            # Anti-infinite-loop checks
            first_id = stores[0].get('id') or stores[0].get('storeCode') or stores[0].get('code')
            if first_id and first_id in seen_ids:
                print(f"-> Infinite pagination loop detected! Page {page} returned already-seen stores. Exiting.")
                break
            
            for s in stores:
                sid = s.get('id') or s.get('storeCode') or s.get('code')
                if sid:
                    seen_ids.add(sid)
                
            print(f"   [SUCCESS] Fetched {len(stores)} nodes on chunk {page}/{total_pages}.")
            all_stores.extend(stores)
            
            if page >= total_pages or len(stores) == 0:
                print(f"-> End of pagination detected at boundary page {page}.")
                break
                
            page += 1
            
            # Rate-Limit Protection
            sleep_time = random.uniform(3.5, 7.5)
            print(f"   [RATE-LIMIT] Cooling down for {sleep_time:.2f}s before fetching next block...")
            time.sleep(sleep_time)
            
        except requests.exceptions.Timeout:
            print(f"   [EXCEPTION] Request TIMEOUT on page {page}. Backing off.")
            consecutive_errors += 1
            time.sleep(random.uniform(5, 10))
            if consecutive_errors >= max_errors:
                break
        except Exception as e:
            print(f"   [EXCEPTION] Generic crash on page {page}: {e}")
            break
            
    return all_stores

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="KFC Store Data Synchronizer")
    parser.add_argument('--city', type=str, required=True, help="City Name e.g. 天津")
    args = parser.parse_args()
    
    target_city = args.city
    profile = get_city_profile(target_city)
    
    if not profile:
        print(f"Could not map administrative & LBS parameters for '{target_city}'.")
        sys.exit(1)
        
    print(f"[OK] Master LBS Configuration applied for '{target_city}': {profile}")
    stores = fetch_store_data(profile, target_city)
    
    if not stores:
        print("No valid assets were downloaded. Terminated.")
        sys.exit(0)
        
    print(f"\n[OK] Extracted a total of {len(stores)} raw assets. Processing geographic adjustments...")
    
    final_output = []
    flat_data = []
    
    for item in stores:
        raw_lat = item.get("lat") or item.get("latitude")
        raw_lng = item.get("lng") or item.get("longitude")
        gcj_lng, gcj_lat = None, None
        
        if raw_lat and raw_lng:
            try:
                # KFC typically employs standard BD09 inside their core engine like MCD
                gcj_lng, gcj_lat = bd09_to_gcj02(float(raw_lng), float(raw_lat))
            except:
                pass
                
        structured = {
            "Internal ID": item.get('id') or item.get('storeCode'),
            "Store Name": item.get('name') or item.get('storeName'),
            "Full Address": item.get('address'),
            "Business Hours": item.get('businessTime') or item.get('openTime'),
            "Store Image": item.get("bookingEndtime") or item.get('picUrl') or item.get('logo'),
            "Is Opening": item.get("businessStatus", 1) == 1,
            "Coordinates BD09_Lat": raw_lat,
            "Coordinates BD09_Lng": raw_lng,
            "Coordinates GCJ02_Lat": round(gcj_lat, 6) if gcj_lat else None,
            "Coordinates GCJ02_Lng": round(gcj_lng, 6) if gcj_lng else None
        }
        
        # Append full dict for JSON
        item['location_gcj02'] = {
            "latitude": round(gcj_lat, 6) if gcj_lat else None,
            "longitude": round(gcj_lng, 6) if gcj_lng else None
        }
        final_output.append(item)
        flat_data.append(structured)

    # Output paths
    output_filename_json = f"{target_city}_kfc_stores_data.json"
    output_path_json = os.path.join("/Users/aks/.gemini/antigravity/scratch/kfc_analysis/", output_filename_json)
    
    with open(output_path_json, "w", encoding="utf-8") as f:
        json.dump(final_output, f, indent=4, ensure_ascii=False)

    # Excel export
    output_filename_excel = f"{target_city}_kfc_stores_data.xlsx"
    output_path_excel = os.path.join("/Users/aks/.gemini/antigravity/scratch/kfc_analysis/", output_filename_excel)
    
    df = pd.DataFrame(flat_data)
    df.to_excel(output_path_excel, index=False)
    
    print(f"[DONE] Successfully persisted robust data packages to:\n  - JSON: {output_path_json}\n  - EXCEL: {output_path_excel}")
