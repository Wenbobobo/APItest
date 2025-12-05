import json
import pandas as pd
import os

RESULTS_FILE = "rag_benchmark/data/benchmark_results.json"
REPORT_FILE = "rag_benchmark/FINAL_RAG_REPORT.md"

def generate_report():
    if not os.path.exists(RESULTS_FILE):
        print(f"Results file {RESULTS_FILE} not found.")
        return

    with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
        results = json.load(f)
        
    df = pd.DataFrame(results)
    
    # Calculate stats
    total = len(df)
    success_count = df['response'].apply(lambda x: x['success']).sum()
    avg_latency = df['response'].apply(lambda x: x['latency']).mean()
    
    report_content = f"""# Nanshan Museum RAG Benchmark Report

## 1. Overview
**Total Questions**: {total}
**Successful Responses**: {success_count}
**Success Rate**: {success_count/total*100:.2f}%
**Average Latency**: {avg_latency:.2f}s

## 2. Test Environment
- **SDK**: DashScope Python SDK
- **Model/App**: Aliyun Bailian App (RAG enabled)
- **Data Source**: `南山博物馆.xlsx` (Processed to `data/artifacts.json`)

## 3. Sample Interactions
Here are a few examples of questions and the RAG application's responses:

"""
    
    # Add samples
    samples = df.sample(min(5, len(df)))
    for _, row in samples.iterrows():
        q = row['question']
        res = row['response']
        output = res['output'] if res['success'] else f"ERROR: {res['error']}"
        latency = res['latency']
        
        report_content += f"### Question: {q}\n"
        report_content += f"**Artifact**: {row['artifact_name']}\n"
        report_content += f"**Response** ({latency:.2f}s):\n> {output}\n\n---\n\n"
        
    # Add command outputs section as requested
    report_content += """## 4. Command Outputs
### `uv pip list` (Dependencies)
```
"""
    try:
        import subprocess
        result = subprocess.run(["uv", "pip", "list"], capture_output=True, text=True, check=True)
        report_content += result.stdout
    except Exception as e:
        report_content += f"Error running uv pip list: {e}\n"
        
    report_content += "```\n"

    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write(report_content)
        
    print(f"Report generated at {REPORT_FILE}")

if __name__ == "__main__":
    generate_report()
