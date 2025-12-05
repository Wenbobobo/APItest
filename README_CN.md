# 博物馆导览 RAG 系统 - 商业级基准测试演示

本仓库展示了一个专为博物馆导览设计的商业级 RAG（检索增强生成）系统。它包含完整的基准测试流水线、API 集成测试以及数据处理工作流，所有内容均使用现代 Python 工具 (`uv`) 进行管理。

[English Documentation](README.md)

## 架构

本系统采用标准的 RAG 架构，集成阿里云百炼 (DashScope) 平台进行检索与生成。

```mermaid
graph TD
    User[用户提问] --> API[API 网关 / SDK]
    API --> RAG["RAG 应用 (阿里云百炼)"]
    
    subgraph "知识库"
        Raw[Excel 数据] --> Process[数据处理]
        Process --> KB[向量数据库]
    end
    
    RAG -->|检索| KB
    KB -->|上下文| RAG
    RAG -->|生成| LLM[大语言模型]
    LLM --> Response[最终回答]
    Response --> User
```

## 交互流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant S as 系统 (SDK)
    participant B as 百炼应用
    
    U->>S: 询问文物信息 (例如："银币的历史")
    S->>B: 发送提示词 + 会话 ID
    B->>B: 从知识库检索相关上下文
    B->>B: 使用 LLM 生成回答
    B-->>S: 返回回答 + 新会话 ID
    S-->>U: 显示回答
```

## 仓库结构

```
.
├── config.yaml              # API 凭证 (未提交)
├── pyproject.toml           # 依赖定义
├── README.md                # 英文文档
├── README_CN.md             # 中文文档
├── api_tests/               # API 功能验证
│   ├── test_bailian_api.py  # API 端点测试脚本
│   └── API_TEST_REPORT.md   # 详细 API 测试报告
└── rag_benchmark/           # RAG 基准测试流水线
    ├── data/                # 处理后的数据和结果
    ├── process_data.py      # 数据摄入脚本
    ├── generate_test_set.py # 问题生成脚本
    ├── benchmark_rag.py     # 执行脚本
    ├── generate_report.py   # 报告生成脚本
    └── FINAL_RAG_REPORT.md  # 基准测试结果
```

## 部署与使用

### 前置要求
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (现代 Python 包管理器)

### 1. 安装
初始化项目并安装依赖：
```bash
# 如果尚未安装 uv
pip install uv

# 同步依赖
uv sync
```

### 2. 配置
在根目录创建 `config.yaml`：
```yaml
APPid: "YOUR_APP_ID"
APIkey: "YOUR_API_KEY"
```

### 3. 运行 API 测试
验证连接和基础 API 功能：
```bash
uv run api_tests/test_bailian_api.py
```
查看 `api_tests/API_TEST_REPORT.md` 获取详细结果。

### 4. 运行 RAG 基准测试
执行完整的基准测试流水线：

**步骤 A: 处理数据**
摄入 Excel 文件并下载图片：
```bash
uv run rag_benchmark/process_data.py
```

**步骤 B: 生成测试集**
基于文物生成模拟用户问题：
```bash
uv run rag_benchmark/generate_test_set.py
```

**步骤 C: 执行基准测试**
针对实时 RAG 应用运行问题测试：
```bash
uv run rag_benchmark/benchmark_rag.py
```

**步骤 D: 生成报告**
将结果编译为可读报告：
```bash
uv run rag_benchmark/generate_report.py
```
查看 `rag_benchmark/FINAL_RAG_REPORT.md` 获取最终分析。

## 性能
请参阅 `rag_benchmark/FINAL_RAG_REPORT.md` 查看最新的基准测试运行情况，包括成功率、延迟指标和示例问答对。
