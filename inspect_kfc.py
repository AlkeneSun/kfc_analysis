from playwright.sync_api import sync_playwright
import time

def handle_response(response):
    url = response.url
    if any(x in url for x in ['api', 'store', 'shop', 'list', 'areacode', 'region']):
        try:
            body = response.json()
            if body:
                print(f"--- Captured API: {url} ---")
                print(f"Status: {response.status}")
                print("Request Headers:")
                for k, v in response.request.headers.items():
                    if k.lower() in ['user-agent', 'content-type', 'authorization', 'token', 'referer']:
                        print(f"  {k}: {v}")
                
                if response.request.post_data:
                    print(f"POST Payload: {response.request.post_data}")
                    
                print("Response Snippet:")
                print(str(body)[:400])
                print("-" * 50)
        except Exception:
            pass

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
            viewport={'width': 390, 'height': 844}
        )
        page = context.new_page()
        page.on("response", handle_response)
        print("Navigating to KFC page...")
        page.goto("https://kfc.98kaquan.com/#/pages/store/index?from=1&orderId=4771060380991781818", wait_until="networkidle")
        time.sleep(8)
        browser.close()

if __name__ == "__main__":
    run()
