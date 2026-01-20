from typing import TypedDict, List, Dict, Any, Annotated, Optional
import operator

class AgentState(TypedDict):
    industry: str
    date_range: Dict[str, str] # {"from": "...", "to": "..."}
    focus: Optional[str]
    search_results: Annotated[List[Dict], operator.add]
    extracted_data: Annotated[List[Dict], operator.add]
    impact_items: Annotated[List[Dict], operator.add]
    final_report: Optional[Dict]
    logs: Annotated[List[str], operator.add]
