import json
import yaml
import time
from dashscope import Application

# Load config
config_path = "config.yaml"
with open(config_path, 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

APP_ID = config.get('APPid')
API_KEY = config.get('APIkey')

if not APP_ID or not API_KEY:
    print("Error: APPid or APIkey not found in config.yaml")
    exit(1)

TEST_SET_FILE = "rag_benchmark/data/test_set.json"
RESULTS_FILE = "rag_benchmark/data/benchmark_results.json"

def call_rag_app(prompt, session_id=None):
    start_time = time.time()
    try:
        response = Application.call(
            app_id=APP_ID,
            prompt=prompt,
            api_key=API_KEY,
            session_id=session_id
        )
        
        latency = time.time() - start_time
        
        if response.status_code != 200:
            return {
                "success": False,
                "error": response.message,
                "latency": latency,
                "output": None,
                "session_id": None,
                "request_id": response.request_id
            }
            
        return {
            "success": True,
            "error": None,
            "latency": latency,
            "output": response.output.text,
            "session_id": response.output.session_id,
            "request_id": response.request_id
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "latency": time.time() - start_time,
            "output": None,
            "session_id": None,
            "request_id": None
        }

def run_benchmark():
    with open(TEST_SET_FILE, 'r', encoding='utf-8') as f:
        test_set = json.load(f)
        
    results = []
    print(f"Starting benchmark with {len(test_set)} questions...")
    
    for i, item in enumerate(test_set):
        print(f"[{i+1}/{len(test_set)}] Asking: {item['question']}")
        
        # Run single turn for now to test RAG retrieval
        res = call_rag_app(item['question'])
        
        result_entry = {
            "artifact_id": item['artifact_id'],
            "artifact_name": item['artifact_name'],
            "question": item['question'],
            "response": res
        }
        results.append(result_entry)
        
        # Sleep briefly to avoid rate limits if necessary
        time.sleep(1)
        
    with open(RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        
    print(f"Benchmark completed. Results saved to {RESULTS_FILE}")

if __name__ == "__main__":
    run_benchmark()
