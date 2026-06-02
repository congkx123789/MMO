import requests
import json

BASE_URL = "http://127.0.0.1:80/api/v1"

def print_header(title):
    print(f"\n{'='*50}\n{title}\n{'='*50}")

def test_api():
    # 1. Register User
    print_header("1. Testing Register User")
    register_payload = {
        "email": "test_mmo@example.com",
        "username": "test_mmo_user",
        "password": "strongpassword123",
        "full_name": "MMO Test Account"
    }
    
    # Check if already exists or try register
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=register_payload)
        print(f"Register Status Code: {response.status_code}")
        print(f"Register Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"Register failed: {e}")

    # 2. Login User
    print_header("2. Testing Login User")
    login_payload = {
        "email": "test_mmo@example.com",
        "password": "strongpassword123"
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=login_payload)
    print(f"Login Status Code: {response.status_code}")
    login_data = response.json()
    print(f"Login Response: {json.dumps(login_data, indent=2)}")
    
    access_token = login_data.get("access_token")
    if not access_token:
        print("Login failed, no access token found.")
        return

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # 3. Create Channel
    print_header("3. Testing Create Channel")
    channel_payload = {
        "name": "Finance Tips Vietnam",
        "niche": "Personal Finance",
        "description": "Daily short videos about savings and investment strategies for Vietnamese youth.",
        "target_language": "vi",
        "agent_type": "faceless",
        "config": {
            "target_platforms": ["tiktok", "youtube"]
        }
    }
    response = requests.post(f"{BASE_URL}/channels/", json=channel_payload, headers=headers)
    print(f"Create Channel Status Code: {response.status_code}")
    channel_data = response.json()
    print(f"Create Channel Response: {json.dumps(channel_data, indent=2, ensure_ascii=False)}")
    
    channel_id = channel_data.get("id")

    # 4. Get Channels List
    print_header("4. Testing List Channels")
    response = requests.get(f"{BASE_URL}/channels/", headers=headers)
    print(f"List Channels Status Code: {response.status_code}")
    channels_list = response.json()
    print(f"List Channels Response: {json.dumps(channels_list, indent=2, ensure_ascii=False)}")

    if channel_id:
        # 5. Trigger Content Generation Pipeline
        print_header("5. Testing Content Generation Pipeline (Trigger)")
        content_payload = {
            "channel_id": channel_id,
            "topic": "Làm thế nào để tiết kiệm 10 triệu đầu tiên?",
            "style": "educational",
            "duration_seconds": 60,
            "platform": "tiktok",
            "extra_instructions": "Giọng đọc truyền cảm, hình ảnh minh họa sinh động."
        }
        response = requests.post(f"{BASE_URL}/content/generate", json=content_payload, headers=headers)
        print(f"Generate Content Status Code: {response.status_code}")
        print(f"Generate Content Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")


if __name__ == "__main__":
    test_api()
