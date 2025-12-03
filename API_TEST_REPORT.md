# 阿里云百炼应用 API 测试报告

## 1. 测试概述
本报告记录了对阿里云百炼（Bailian）应用 API 的功能测试过程与结果。测试涵盖了基础对话、多轮对话、流式输出以及参数配置等核心功能。

**测试时间**: 2025-12-03
**测试脚本**: `test_bailian_api.py`
**配置文件**: `config.yaml` (包含 `APPid` 和 `APIkey`)

## 2. 测试环境与配置
测试基于 Python 环境执行，依赖 `requests` 和 `pyyaml` 库。

### 配置文件结构 (`config.yaml`)
```yaml
APPid: <YOUR_APP_ID>
APIkey: <YOUR_API_KEY>
```

### 基础 URL
`https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`

## 3. 测试内容与结果

### 3.1 简单文本提示 (Simple Prompt)
**测试目的**: 验证最基础的单轮问答功能。
**请求载荷**:
```json
{
  "input": {
    "prompt": "Hello, who are you? Please answer in English."
  },
  "parameters": {}
}
```
**测试结果**: ✅ 通过
API 返回了包含 `output.text` 的 JSON 响应，正确回答了身份问题。

### 3.2 消息格式 (Messages Format)
**测试目的**: 验证类似 Chat 格式的 `messages` 列表输入。
**请求载荷**:
```json
{
  "input": {
    "messages": [
      {"role": "user", "content": "What is 10 + 10?"}
    ]
  },
  "parameters": {}
}
```
**测试结果**: ✅ 通过
API 正确解析了 `messages` 结构并返回了计算结果。

### 3.3 流式输出 (Streaming Output)
**测试目的**: 验证 SSE (Server-Sent Events) 流式响应功能，用于实时显示生成内容。
**关键配置**:
*   Header: `Accept: text/event-stream`
*   Body Parameter: `"incremental_output": true`
**测试结果**: ✅ 通过
脚本成功接收到一系列 `data:` 开头的事件流，并逐步打印出了生成的内容。

### 3.4 参数配置 (Parameters)
**测试目的**: 验证模型参数（如 `temperature`, `top_p`）的有效性。
**请求载荷**:
```json
{
  "input": {
    "prompt": "Write a poem about coding."
  },
  "parameters": {
    "temperature": 0.1,
    "top_p": 0.5
  }
}
```
**测试结果**: ✅ 通过
API 接受了参数配置并返回了符合预期的生成内容（低温度下生成内容更确定）。

### 3.5 多轮对话 (Multi-turn Conversation)
**测试目的**: 验证基于 `session_id` 的上下文记忆功能。
**测试流程**:
1.  **Turn 1**: 发送 "My name is Antigravity."，记录返回的 `session_id`。
2.  **Turn 2**: 发送 "What is my name?" 并携带 Turn 1 的 `session_id`。
**测试结果**: ✅ 通过
Turn 2 的回答正确引用了 Turn 1 中提供的名字 "Antigravity"，证明上下文保持成功。

## 4. 完整测试脚本代码
以下是用于执行上述测试的 Python 脚本 `test_bailian_api.py`：

```python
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
```

## 5. 如何复现
1.  确保 `d:\zWenbo\AI\Work\APItest` 目录下存在 `config.yaml` 文件，并填入有效的 `APPid` 和 `APIkey`。
2.  确保安装了 Python 依赖：
    ```bash
    pip install requests pyyaml
    ```
3.  运行测试脚本：
    ```bash
    python d:\zWenbo\AI\Work\APItest\test_bailian_api.py
    ```
4.  查看控制台输出，确认所有测试项均返回 `Status Code: 200` 且内容符合预期。
