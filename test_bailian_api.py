import yaml
import requests
import json
import os

# Load config
config_path = r"d:\zWenbo\AI\Work\APItest\config.yaml"
with open(config_path, 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

APP_ID = config.get('APPid')
API_KEY = config.get('APIkey')

if not APP_ID or not API_KEY:
    print("Error: APPid or APIkey not found in config.yaml")
    exit(1)

BASE_URL = f"https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def test_simple_prompt():
    print("\n--- Testing Simple Prompt ---")
    data = {
        "input": {
            "prompt": "Hello, who are you? Please answer in English."
        },
        "parameters": {}
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=data)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print("Error Response:", response.text)
    except Exception as e:
        print(f"Request failed: {e}")

def test_messages_format():
    print("\n--- Testing Messages Format ---")
    data = {
        "input": {
            "messages": [
                {"role": "user", "content": "What is 10 + 10?"}
            ]
        },
        "parameters": {}
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=data)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print("Error Response:", response.text)
    except Exception as e:
        print(f"Request failed: {e}")

def test_streaming():
    print("\n--- Testing Streaming ---")
    data = {
        "input": {
            "prompt": "Count from 1 to 3."
        },
        "parameters": {
            "incremental_output": True
        }
    }
    
    try:
        stream_headers = headers.copy()
        stream_headers["Accept"] = "text/event-stream"
        response = requests.post(BASE_URL, headers=stream_headers, json=data, stream=True)
        print(f"Status Code: {response.status_code}")
        print(f"Headers: {response.headers}")
        if response.status_code == 200:
            print("Streaming Response:")
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    print(f"Received: {decoded_line}")
        else:
            print("Error Response:", response.text)
    except Exception as e:
        print(f"Request failed: {e}")

def test_parameters():
    print("\n--- Testing Parameters (Temperature, Top_P) ---")
    data = {
        "input": {
            "prompt": "Write a poem about coding."
        },
        "parameters": {
            "temperature": 0.1,
            "top_p": 0.5
        }
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=data)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print("Error Response:", response.text)
    except Exception as e:
        print(f"Request failed: {e}")

def test_multi_turn():
    print("\n--- Testing Multi-turn Conversation ---")
    # Step 1: First turn
    data1 = {
        "input": {
            "prompt": "My name is Antigravity."
        },
        "parameters": {}
    }
    
    session_id = None
    try:
        print("Sending Turn 1...")
        response1 = requests.post(BASE_URL, headers=headers, json=data1)
        if response1.status_code == 200:
            res_json = response1.json()
            print("Turn 1 Response:", json.dumps(res_json, indent=2, ensure_ascii=False))
            session_id = res_json.get("output", {}).get("session_id")
        else:
            print("Turn 1 Error:", response1.text)
            return
    except Exception as e:
        print(f"Turn 1 failed: {e}")
        return

    if not session_id:
        print("No session_id returned, skipping Turn 2.")
        return

    # Step 2: Second turn with session_id
    data2 = {
        "input": {
            "prompt": "What is my name?",
            "session_id": session_id
        },
        "parameters": {}
    }
    
    try:
        print(f"Sending Turn 2 with session_id: {session_id}...")
        response2 = requests.post(BASE_URL, headers=headers, json=data2)
        if response2.status_code == 200:
            print("Turn 2 Response:", json.dumps(response2.json(), indent=2, ensure_ascii=False))
        else:
            print("Turn 2 Error:", response2.text)
    except Exception as e:
        print(f"Turn 2 failed: {e}")

if __name__ == "__main__":
    test_simple_prompt()
    test_messages_format()
    test_streaming()
    test_parameters()
    test_multi_turn()
