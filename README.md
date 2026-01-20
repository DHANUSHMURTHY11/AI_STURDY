# Market Research & Impact Analysis Framework

A Backend Framework that automates market research using Agentic AI and MCP.

## Architecture

- **Orchestration**: LangGraph ("Brain")
- **Tools**: MCP Server ("Hands")
- **LLM**: Ollama (Llama3/Mistral)

### Agents
1. **Collector**: Searches web and fetches URLs.
2. **Extractor**: Extracts competitors, pricing, themes.
3. **Impact**: Scores items based on industry context.
4. **Writer**: Aggregates final report.

## Setup

1. **Prerequisites**:
   - Python 3.10+
   - Ollama installed and running (`ollama serve`)
   - Model pulled: `ollama pull llama3`

2. **Installation**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Running the API**:
   ```bash
   # Run from the root directory
   python -m api.main
   ```
   Server runs at `http://localhost:8000`.

## API Usage

### Analyze Industry
```http
POST /analyze
{
    "industry": "NBFC",
    "from": "2026-01-01",
    "to": "2026-01-15",
    "focus": "regulatory"
}
```

### Chat with Report
```http
POST /chat
{
    "report_id": "<ID_FROM_ANALYZE>",
    "question": "What are the risks?"
}
```
