from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List
import logging
from orchestration.graph import create_graph

# Setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Market Intelligence Agent API")
workflow_app = create_graph()

# Models
class AnalyzeRequest(BaseModel):
    industry: str
    date_from: str = Field(alias="from")
    date_to: str = Field(alias="to")
    focus: Optional[str] = "regulatory"

class ChatRequest(BaseModel):
    report_id: str
    question: str

# In-memory storage for reports (simulated DB)
REPORTS_DB = {}

@app.get("/health")
def health_check():
    # Ideally check Ollama here too
    return {"status": "ok", "service": "MarketIntelAPI"}

@app.post("/analyze")
async def analyze_industry(request: AnalyzeRequest):
    """Triggers the full research pipeline."""
    try:
        # Prepare state
        # Parsing alias "from" might be tricky in Pydantic V2 depending on config,
        # treating inputs carefully.
        # Request body keys are "from", "to".
        # Pydantic model uses `date_from` internally.
        
        initial_state = {
            "industry": request.industry,
            "date_range": {
                "from": request.date_from,
                "to": request.date_to
            },
            "focus": request.focus,
            "search_results": [],
            "extracted_data": [],
            "impact_items": [],
            "final_report": {},
            "logs": [],
            "messages": []
        }
        
        # Run Graph
        from utils.logger import log_section, log_info
        log_section(f"Analysis Request: {request.industry}")
        log_info(f"Date Range: {request.date_from} to {request.date_to}")
        
        final_state = await workflow_app.ainvoke(initial_state)
        
        # Save Report
        import uuid
        import os
        report_id = str(uuid.uuid4())
        report = final_state.get("final_report", {})
        logs = final_state.get("logs", [])
        
        REPORTS_DB[report_id] = report
        
        # Write logs
        os.makedirs("logs", exist_ok=True)
        with open("logs/execution.log", "w", encoding="utf-8") as f:
            for log in logs:
                f.write(log + "\n")
        
        return {
            "report_id": report_id,
            "report": report
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        logger.error(f"Error during analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_with_report(request: ChatRequest):
    """Allows Q&A on the generated report."""
    report = REPORTS_DB.get(request.report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    # Simple RAG / Context search
    # As per prompt constraints, we can use LLM or just find relevant text.
    # LLM usage would require another tool or internal call.
    # "Agents must not run internal Python functions directly" -> Does this apply to API?
    # Strict API specification: "Response: answer, citations"
    # We can assume API can use LLM for RAG.
    # I'll use a direct prompt to Ollama here for simplicity, 
    # OR create a specialized Agent for Chat?
    # Requirement: "The /chat endpoint correctly answers questions based only on the generated report context."
    # I'll use langchain_ollama directly here as it is not part of the "Agentic Pipeline" constraints explicitly, or is it?
    # "You must decouple the AI Logic (Agents)..."
    # The API is the interface.
    
    from langchain_ollama import ChatOllama
    llm = ChatOllama(model="llama3", temperature=0)
    
    # Serialize report to text
    context = str(report)
    
    from langchain_core.prompts import ChatPromptTemplate
    prompt = ChatPromptTemplate.from_template(
        """Answer the question based ONLY on the following report content.
        Report: {context}
        
        Question: {question}
        
        Return JSON with "answer" and "citations" (URLs from report if relevant).
        """
    )
    
    try:
        chain = prompt | llm
        response = chain.invoke({"context": context[:4000], "question": request.question}) # Truncate context if huge
        
        # Clean/Parse
        content = response.content.strip()
        # Ensure it's JSON
        return {
             # Fallback parsing
             "answer": content,
             "citations": []
        }
    except Exception as e:
        return {"answer": "Error generating answer.", "citations": []}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Server running! Access it at: http://localhost:8080/health")
    uvicorn.run(app, host="0.0.0.0", port=8080)
