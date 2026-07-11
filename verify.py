import urllib.request
import json
import sys

API_BASE = "http://127.0.0.1:8000/api"

def request(path, method="GET", data=None):
    url = f"{API_BASE}{path}"
    req_data = None
    headers = {}
    
    if data is not None:
        req_data = json.dumps(data).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        
    req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as res:
            return json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.read().decode('utf-8')}")
        sys.exit(1)
    except Exception as e:
        print(f"Connection Error: {e}")
        sys.exit(1)

def run_tests():
    print("--- STARTING SYSTEM INTEGRATION VERIFICATION ---")
    
    # 1. Verify Menu Items Listing
    print("\n1. Verifying menu items retrieval...")
    menu = request("/menu")
    print(f"Success: Menu lists {len(menu)} items.")
    for idx, item in enumerate(menu[:3]):
        print(f"   [{idx + 1}] {item['name']} - {item['category']} (Rs. {item['price']})")
        
    # 2. Verify AI-powered search
    print("\n2. Verifying AI search with query: 'something spicy and vegetarian under 200 rupees'...")
    search_results = request("/menu/search?q=something%20spicy%20and%20vegetarian%20under%20200%20rupees")
    print(f"Success: Search returned {len(search_results)} matching dishes:")
    for item in search_results:
        print(f"   - {item['name']}: Price: Rs. {item['price']}, Veg: {item['is_vegetarian']}, Spicy: {item['is_spicy']}, Score: {item['score']}")
    
    # Assert conditions
    if len(search_results) == 0:
        print("Error: Search returned 0 results!")
        sys.exit(1)
    if search_results[0]['price'] > 200:
        print(f"Error: First item exceeds 200 rupees constraint! Details: {search_results[0]}")
        sys.exit(1)
    if not search_results[0]['is_vegetarian'] or not search_results[0]['is_spicy']:
        print(f"Error: First item is not spicy or vegetarian! Details: {search_results[0]}")
        sys.exit(1)
        
    # 3. Verify Placing Order
    print("\n3. Placing a test customer order for 2 paneer tikkas...")
    paneer_item_id = search_results[0]['id']
    order_payload = {
        "items": [
            {"menu_item_id": paneer_item_id, "quantity": 2}
        ]
    }
    order = request("/orders", method="POST", data=order_payload)
    print(f"Success: Placed Order #{order['id']}, total price: Rs. {order['total_price']}, status: {order['status']}")
    
    # 4. Verify Order Status Flow Transition (Placed -> Confirmed)
    print("\n4. Progressing status for Order #1...")
    status_update = request(f"/orders/{order['id']}/status", method="PUT", data={"status": "Confirmed"})
    print(f"Success: Order #{order['id']} status updated to: {status_update['status']}")

    # 4b. Test invalid transition (Jumping Confirmed -> Ready directly)
    print("4b. Testing status change validator (invalid transition Confirmed -> Ready)...")
    try:
        # Should raise HTTP 400
        url = f"{API_BASE}/orders/{order['id']}/status"
        req_data = json.dumps({"status": "Ready"}).encode("utf-8")
        req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="PUT")
        urllib.request.urlopen(req)
        print("Error: Invalid transition was incorrectly allowed!")
        sys.exit(1)
    except urllib.error.HTTPError as e:
        if e.code == 400:
            print("Success: Invalid status transition was correctly blocked.")
        else:
            print(f"Error: Unexpected HTTP Status {e.code}")
            sys.exit(1)
            
    # 5. Verify Dashboard Metrics calculation
    print("\n5. Verifying Admin dashboard metrics updates...")
    dashboard = request("/dashboard/stats")
    print(f"Success: Dashboard loaded. Today's Revenue: Rs. {dashboard['total_revenue_today']}")
    print(f"Popular Items:")
    for item in dashboard['popular_items']:
        print(f"   - {item['name']}: count: {item['order_count']}")
    print(f"Orders Status Map:")
    for status_info in dashboard['orders_by_status']:
        print(f"   - {status_info['status']}: count: {status_info['count']}")
        
    print("\n--- ALL BACKEND INTEGRATION TESTS PASSED SUCCESSFULLY! ---")

if __name__ == "__main__":
    run_tests()
