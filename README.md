# Test Results Analyser with RAG

A **Retrieval-Augmented Generation (RAG)** system for analyzing automated test results using LangChain, Chroma vector database, and Ollama LLM. Query your test data conversationally using AI.

## Overview

This project provides an intelligent interface to analyze test automation results through a question-answering system:

1. **Vector Database**: Indexes test results in Chroma (using embeddings from `mxbai-embed-large`)
2. **RAG Pipeline**: Retrieves relevant test results and generates AI-powered answers via Ollama (`llama3.2`)
3. **Interactive CLI**: Ask questions about test failures, pass rates, and trends

## Project Structure

```
TestResultsAnalyserWithRAG/
├── vector.py                       # Populate Chroma vector DB from CSV
├── myTestBuddy.py                  # Interactive RAG chat interface
├── GenerateRandomTestResults.py    # Generate sample test data
├── automation-results-random.csv   # Test results dataset
├── requirements.txt                # Python dependencies
├── chrome_langchain_db/            # Persisted Chroma vector database
└── README.md                       # This file
```

## Features

- **Vector Indexing**: Embeds 150+ test results with full metadata (test_id, status, browser, environment, error_message, etc.)
- **Semantic Search**: Finds relevant tests using embeddings (k=5 nearest neighbors)
- **RAG-Powered QA**: Uses Ollama LLM to answer questions about test results
- **Logging & Debugging**: Detailed logs track data loading, document creation, and vector store operations
- **CLI Control**: `--force` and `--upsert` flags for flexible database management
- **Telemetry Control**: Easy disable via environment variable

## Prerequisites

- **Python 3.8+**
- **Ollama**: Running locally (default: `http://127.0.0.1:11434`)
  - Models required: `mxbai-embed-large`, `llama3.2`
  - Install: https://ollama.ai

## Installation

1. Clone or download this repo
2. Create virtual environment:
   ```bash
   python -m venv venv
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### 1. Generate Sample Test Data (Optional)

```bash
python GenerateRandomTestResults.py
```

This creates `automation-results-random.csv` with 150 test results (78% pass rate).

### 2. Populate Vector Database

```bash
python vector.py
```

**Options:**
- `--upsert`: Add documents even if DB exists
  ```bash
  python vector.py --upsert
  ```
- `--force`: Delete existing DB and recreate
  ```bash
  python vector.py --force
  ```

### 3. Query Test Results

```bash
python myTestBuddy.py
```

Example questions:
- "What are the most common error messages in failed tests?"
- "Which browsers have the highest failure rate?"
- "Show me all tests that failed with TimeoutError"
- "What was the average test duration for Search tests?"

Press `q` and Enter to quit.

## How It Works

### Vector Database (`vector.py`)

1. Reads test results from CSV using pandas
2. Creates embeddings for each test result using `mxbai-embed-large`
3. Stores documents in Chroma with full metadata (13 columns)
4. Persists database to `./chrome_langchain_db/`

**Document Structure:**
- **page_content**: Concatenated `test_suite`, `test_name`, `test_status`, `error_message`
- **metadata**: All CSV columns for context (test_id, browser, environment, duration, etc.)
- **id**: Row index (0-149)

### RAG Query Interface (`myTestBuddy.py`)

1. Loads retriever from vector database
2. For each question:
   - Performs semantic search to find k=5 most relevant test results
   - Passes results + question to `llama3.2` LLM
   - Returns AI-generated answer based on test data context

## CSV Format

Expected columns:

| Column | Type | Example |
|--------|------|---------|
| test_id | str | TC-001 |
| timestamp | str | 2025-02-11T14:25:00Z |
| test_suite | str | Search |
| test_name | str | TC-Search-16 |
| test_file | str | tests/search.spec.ts |
| browser | str | Edge |
| environment | str | Staging |
| test_status | str | FAIL / PASS |
| duration_ms | int | 9861 |
| error_message | str | TimeoutError: waiting for selector ... |
| attempts | int | 4 |
| build_id | str | build-4635 |
| device | str | Desktop |

## Configuration

### Disable Chroma Telemetry

**Option 1: Temporary (current session)**
```powershell
$env:CHROMA_TELEMETRY='false'
python vector.py
```

**Option 2: Permanent (Windows)**
```powershell
setx CHROMA_TELEMETRY "false"
# Restart terminal
```

### Change Models

Edit the model names in source files:

- `vector.py` (line ~20): `OllamaEmbeddings(model="mxbai-embed-large")`
- `myTestBuddy.py` (line ~5): `OllamaLLM(model="llama3.2")`

## Troubleshooting

### Ollama Connection Error
```
Connection refused: http://127.0.0.1:11434
```
**Fix**: Start Ollama: `ollama serve`

### Missing Models
```
Error: model not found or not loaded
```
**Fix**: Pull models:
```bash
ollama pull mxbai-embed-large
ollama pull llama3.2
```

### Failed Tests Not Showing in Vector DB

If you notice failed tests are missing after initial run, the script skipped adding documents because the DB already exists. Fix:

```bash
python vector.py --force
```

This deletes the old DB and recreates it with all test results.

## Dependencies

- **langchain**: LLM orchestration framework
- **langchain-ollama**: Ollama embeddings & LLM integration
- **langchain-chroma**: Chroma vector database integration
- **pandas**: CSV parsing and data manipulation

## Architecture

```
Question Input
    ↓
myTestBuddy.py (RAG Pipeline)
    ↓
Chroma Semantic Search
    ↓
Top-5 Similar Test Results
    ↓
LLM Prompt (llama3.2)
    ↓
AI-Generated Answer
```

## Example Workflow

1. **Generate test data** (optional):
   ```bash
   python GenerateRandomTestResults.py
   ```

2. **Index into vector DB**:
   ```bash
   python vector.py
   ```
   Output: 150 documents indexed, including 29 failed tests

3. **Ask questions**:
   ```bash
   python myTestBuddy.py
   ```
   ```
   Ask your question (q to quit): Which tests failed with TimeoutError?
   
   [Retrieves relevant failures and generates answer]
   ```

## Future Enhancements

- [ ] Add filters by date range, browser, or environment
- [ ] Export results to JSON/CSV
- [ ] Batch question processing
- [ ] Visualization of test trends
- [ ] CI/CD pipeline integration

## Support

For issues or questions, refer to:
- [LangChain Documentation](https://python.langchain.com/)
- [Chroma Documentation](https://docs.trychroma.com/)
- [Ollama GitHub](https://github.com/ollama/ollama)