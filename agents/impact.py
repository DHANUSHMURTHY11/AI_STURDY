import asyncio
import json
from orchestration.state import AgentState
from orchestration.mcp_client import call_mcp_tool
from utils.logger import log_agent_start

async def impact_node(state: AgentState):
    """
    Impact Agent: Analyzes extracted data to assign Impact Score.
    """
    log_agent_start("Impact Agent", "Scoring intelligence items")
    extracted_data = state["extracted_data"]
    industry = state["industry"]
    logs = []
    
    impact_items = []
    
    # Process all extracted data
    for item in extracted_data:
        logs.append(f"[ImpactAgent] calling tool: impact_score")
        
        # Tool expects item_json string
        score_json = await call_mcp_tool("impact_score_tool", {
            "item_json": json.dumps(item), 
            "context": f"{industry} Market Analysis"
        })
        
        score_data = {}
        if isinstance(score_json, dict):
             score_data = score_json
        elif isinstance(score_json, str):
             try:
                 score_data = json.loads(score_json)
             except:
                 score_data = {}
                 
        # Merge
        item.update(score_data)
        impact_items.append(item)
            
    return {
        "impact_items": impact_items,
        "logs": logs
    }
