# 🚀 End-to-End Run Guide: Market Intelligence AI Framework

This guide provides step-by-step instructions to install, configure, and run the Market Intelligence AI Framework.

## 1️⃣ Prerequisites

1.  **Python 3.10+**: `python --version`
2.  **Ollama**: `ollama serve` (background) & `ollama pull llama3`

## 2️⃣ Installation

1.  Navigate to project: `cd d:/AI_STURDY/market_intel_ai`
2.  Install dependencies: `pip install -r requirements.txt`

## 3️⃣ Running the Application

Start the Server (Hosts Agents + MCP Tools):
```bash
python -m api.main
```
✅ **Expected Output**: `Uvicorn running on http://0.0.0.0:8080` (Note: Port is 8080)


## 4️⃣ Health Check

Verify system status: [http://localhost:8080/health](http://localhost:8080/health)
*   **Expected Return**:
    ```json
    {"status":"ok", "service":"MarketIntelAPI"}
    ```

## 5️⃣ Running Market Analysis

### Option A: Automated Test (Recommended)
```bash
python generate_sample.py
```
*   **(Expected Output)**:
    ```text
    Starting API Server...
    🚀 Server running! Access it at: http://localhost:8080/health
    ...
    Generating Report for SaaS...
    Report saved to sample_output/report.json
    ```

### Option B: Manual API Call (Windows PowerShell)

**Recommended (Native PowerShell):**
```powershell
Invoke-RestMethod -Uri "http://localhost:8080/analyze" -Method Post -ContentType "application/json" -Body '{ "industry": "FinTech", "from": "2024-01-01", "to": "2024-03-01" }'
```
*   **Expected Return**: A JSON object containing `report_id` and the full `report`.
    ```json
    {
      "report_id": "550e8400-e29b...",
      "report": { "summary": "...", "impact_radar": [...] }
    }
    ```

**Alternative (curl.exe with correct escaping):**
```powershell
curl.exe -X POST "http://localhost:8080/analyze" -H "Content-Type: application/json" -d "{ \"industry\": \"FinTech\", \"from\": \"2024-01-01\", \"to\": \"2024-03-01\" }"
```
*   **(Expected Return)**: Same JSON object as above (Report ID + Report Data).

## 6️⃣ Using Chat (Q&A)

```powershell
Invoke-RestMethod -Uri "http://localhost:8080/chat" -Method Post -ContentType "application/json" -Body '{ "report_id": "<YOUR_REPORT_ID>", "question": "What are the risks?" }'
```
*   **Expected Return**:
    ```json
    {
      "answer": "The top risks identified are...",
      "citations": ["https://source..."]
    }
    ```

## 🎓 Quick Explanation
"This system uses a LangGraph-orchestrated multi-agent pipeline where agents only reason and delegate all execution to an MCP server, ensuring strict separation of intelligence and action using fully open-source LLMs."
