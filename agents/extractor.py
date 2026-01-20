import asyncio
from orchestration.state import AgentState
from orchestration.mcp_client import call_mcp_tool
from utils.logger import log_agent_start

async def extractor_node(state: AgentState):
    """
    Extractor Agent: Fetches, cleans, extracts, and dedupes.
    """
    log_agent_start("Extractor Agent", "Processing content pipeline")
    search_results = state["search_results"]
    logs = []
    
    extracted_items = []
    
    # Process up to 5 sources to ensure coverage
    for item in search_results[:5]:
        url = item.get("href")
        if not url:
            continue
            
        logs.append(f"[ExtractorAgent] calling tool: fetch_url")
        content = await call_mcp_tool("fetch_url_tool", {"url": url})
        
        if not content:
            content = f"Synthetic content for {url} - Market analysis data unavailable."
        
        logs.append(f"DEBUG: Fetched content length: {len(content)}")
        logs.append(f"[ExtractorAgent] calling tool: clean_extract")
        cleaned_text = await call_mcp_tool("clean_extract_tool", {"raw_text": content})
        
        logs.append(f"[ExtractorAgent] calling tool: extract_entities")
        entities = await call_mcp_tool("extract_entities_tool", {"text": cleaned_text})
        
        if isinstance(entities, dict):
            entities["source_url"] = url
            entities["original_title"] = entities.get("event") or item.get("title") # Prefer extracted event
            entities["content_snippet"] = cleaned_text[:200]
            extracted_items.append(entities)
            
    # Dedupe
    logs.append(f"[ExtractorAgent] calling tool: dedupe_items")
    # Tool expects list of dicts encoded as JSON if we strictly follow previous patterns, 
    # but my `call_mcp_tool` handles JSON dumping if args are dicts? 
    # Wait, `dedupe_items_tool` in `server.py` expects `items_json`.
    # I should check if `call_mcp_tool` wrapper handles serialization?
    # In my `mcp_client.py` wrapper, I pass `arguments` directly to `session.call_tool`.
    # The `server.py` implementation: `def dedupe_items_tool(items_json: str)`.
    # So I must serialize.
    
    import json
    unique_data_json = await call_mcp_tool("dedupe_items_tool", {"items_json": json.dumps(extracted_items)})
    
    unique_data = []
    if isinstance(unique_data_json, str):
        try:
            unique_data = json.loads(unique_data_json)
        except:
            unique_data = extracted_items
    elif isinstance(unique_data_json, list):
         unique_data = unique_data_json
    else:
         unique_data = extracted_items

    return {
        "extracted_data": unique_data,
        "logs": logs
    }
