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
    "Content-Type": "application/json",
    "Accept": "text/event-stream"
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
        response = requests.post(BASE_URL, headers=headers, json=data, stream=True)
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

if __name__ == "__main__":
    test_simple_prompt()
    test_messages_format()
    test_streaming()
