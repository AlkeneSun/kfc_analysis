import requests

url = 'https://kfc.98kaquan.com/api/Mapi/getstores'
payload = {"cityId": "120100", "keyword": "", "page": 1, "pageSize": 50}
headers = {
    'accept': '*/*',
    'accept-language': 'en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7',
    'content-type': 'application/json',
    'origin': 'https://kfc.98kaquan.com',
    'referer': 'https://kfc.98kaquan.com/index.html',
    'user-agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X)'
}

try:
    r = requests.post(url, headers=headers, json=payload, timeout=10)
    print(f"Status 1: {r.status_code}")
    if r.status_code == 200:
        print(r.text[:500])
except Exception as e:
    print(e)

# Try another common uniapp path
url2 = 'https://kfc.98kaquan.com/api/store/list'
try:
    r2 = requests.post(url2, headers=headers, json=payload, timeout=10)
    print(f"Status 2: {r2.status_code}")
    if r2.status_code == 200:
        print(r2.text[:500])
except Exception as e:
    print(e)
