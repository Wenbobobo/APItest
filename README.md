# Museum Guide RAG System - Commercial Benchmark Demo

This repository demonstrates a commercial-grade RAG (Retrieval-Augmented Generation) system designed for museum guides. It includes a complete benchmarking pipeline, API integration tests, and data processing workflows, all managed with modern Python tooling (`uv`).

[中文文档](README_CN.md)

## Architecture

The system follows a standard RAG architecture, integrating the Aliyun Bailian (DashScope) platform for retrieval and generation.

```mermaid
graph TD
    User[User Query] --> API[API Gateway / SDK]
    API --> RAG["RAG Application (Aliyun Bailian)"]
    
    subgraph "Knowledge Base"
        Raw[Excel Data] --> Process[Data Processing]
        Process --> KB[Vector Database]
    end
    
    RAG -->|Retrieve| KB
    KB -->|Context| RAG
    RAG -->|Generate| LLM[Large Language Model]
    LLM --> Response[Final Answer]
    Response --> User
```

## Interaction Flow

```mermaid
sequenceDiagram
    participant U as User
    participant S as System (SDK)
    participant B as Bailian App
    
    U->>S: Ask about artifact (e.g., "History of Silver Coin")
    S->>B: Send Prompt + Session ID
    B->>B: Retrieve relevant context from Knowledge Base
    B->>B: Generate response using LLM
    B-->>S: Return Answer + New Session ID
    S-->>U: Display Answer
```

## Repository Structure

```
.
├── config.yaml              # API Credentials (NOT COMMITTED)
├── pyproject.toml           # Dependency definitions
├── README.md                # This file
├── README_CN.md             # Chinese documentation
├── api_tests/               # API Functionality Verification
│   ├── test_bailian_api.py  # Test script for API endpoints
│   └── API_TEST_REPORT.md   # Detailed API test report
└── rag_benchmark/           # RAG Benchmarking Pipeline
    ├── data/                # Processed data and results
    ├── process_data.py      # Data ingestion script
    ├── generate_test_set.py # Question generation script
    ├── benchmark_rag.py     # Execution script
    ├── generate_report.py   # Report generation script
    └── FINAL_RAG_REPORT.md  # Benchmark results
```

## Deployment & Usage

### Prerequisites
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (Modern Python package manager)

### 1. Setup
Initialize the project and install dependencies:
```bash
# Install uv if not already installed
pip install uv

# Sync dependencies
uv sync
```

### 2. Configuration
Create `config.yaml` in the root directory:
```yaml
APPid: "YOUR_APP_ID"
APIkey: "YOUR_API_KEY"
```

### 3. Run API Tests
Verify the connection and basic API functionality:
```bash
uv run api_tests/test_bailian_api.py
```
Check `api_tests/API_TEST_REPORT.md` for detailed results.

### 4. Run RAG Benchmark
Execute the full benchmark pipeline:

**Step A: Process Data**
Ingest the Excel file and download images:
```bash
uv run rag_benchmark/process_data.py
```

**Step B: Generate Test Set**
Create simulated user questions based on the artifacts:
```bash
uv run rag_benchmark/generate_test_set.py
```

**Step C: Execute Benchmark**
Run the questions against the live RAG application:
```bash
uv run rag_benchmark/benchmark_rag.py
```

**Step D: Generate Report**
Compile the results into a readable report:
```bash
uv run rag_benchmark/generate_report.py
```
Check `rag_benchmark/FINAL_RAG_REPORT.md` for the final analysis.

## Performance
See `rag_benchmark/FINAL_RAG_REPORT.md` for the latest benchmark run, including success rates, latency metrics, and sample Q&A pairs.
