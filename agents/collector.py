import asyncio
from orchestration.state import AgentState
from orchestration.mcp_client import call_mcp_tool
from utils.logger import log_agent_start

async def collector_node(state: AgentState):
    """
    Collector Agent: Identifies valid sources.
    """
    log_agent_start("Collector Agent", "Identifying valid sources")
    industry = state["industry"]
    date_range = state["date_range"]
    focus = state.get("focus", "regulatory, market trends, competitors")
    
    # Create specialized event-driven queries
    queries = [
        f"{industry} funding news {date_range.get('from', '')[:4]}",
        f"{industry} acquisitions mergers {date_range.get('from', '')[:4]}",
        f"{industry} regulatory updates data privacy {date_range.get('from', '')[:4]}",
        f"{industry} product launches features {date_range.get('from', '')[:4]}",
        f"{industry} lawsuits layoffs {date_range.get('from', '')[:4]}"
    ]
    
    logs = state.get("logs", [])
    all_results = []
    
    for q in queries[:2]: # Limit to top 2 to avoid rate limits/time
        logs.append(f"[CollectorAgent] calling tool: search_web ({q})")
        results = await call_mcp_tool("search_web_tool", {"query": q})
        if results:
            all_results.extend(results)
            
    filtered_results = []
    for r in all_results:
        url = r.get("href", "").lower()
        if "wikipedia" in url or "what-is" in url or "definition" in url or "dictionary" in url:
            continue
        filtered_results.append(r)
    
    search_results = filtered_results
    
    if not search_results:
        # Fallback
        logs.append("[CollectorAgent] Retry search with broader query")
        fallback_query = f"{industry} market news analysis"
        logs.append(f"[CollectorAgent] calling tool: search_web")
        search_results = await call_mcp_tool("search_web_tool", {"query": fallback_query})
    
    # Pass only URL metadata to Extractor
    # Collector does NOT fetch content.
    
    return {
        "search_results": search_results or [],
        "logs": logs
    }
