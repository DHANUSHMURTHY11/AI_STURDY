from mcp.server.fastmcp import FastMCP
import json
import logging
from tools import (
    search_web, fetch_url, clean_extract, extract_entities,
    dedupe_items, impact_score, generate_market_report
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("MarketIntelServer")

@mcp.tool()
def search_web_tool(query: str) -> str:
    """Search for external signals using DuckDuckGo."""
    results = search_web(query)
    return json.dumps(results)

@mcp.tool()
def fetch_url_tool(url: str) -> str:
    """Retrieve raw page content."""
    return fetch_url(url)

@mcp.tool()
def clean_extract_tool(raw_text: str) -> str:
    """Remove boilerplate/noise."""
    return clean_extract(raw_text)

@mcp.tool()
def extract_entities_tool(text: str) -> str:
    """Identify competitors, products, and pricing. Returns JSON string."""
    data = extract_entities(text)
    return json.dumps(data)

@mcp.tool()
def dedupe_items_tool(items_json: str) -> str:
    """Remove duplicate news/signals. Input must be JSON string of list."""
    try:
        items = json.loads(items_json)
        unique = dedupe_items(items)
        return json.dumps(unique)
    except Exception as e:
        logger.error(f"Error in dedupe: {e}")
        return json.dumps([])

@mcp.tool()
def impact_score_tool(item_json: str, context: str) -> str:
    """Analyzes extracted data. Input item must be JSON string."""
    try:
        item = json.loads(item_json)
        score_data = impact_score(item, context)
        return json.dumps(score_data)
    except Exception as e:
        logger.error(f"Error in impact: {e}")
        return json.dumps({})

@mcp.tool()
def generate_market_report_tool(data_json: str) -> str:
    """Compiles final report. Input data must be JSON string."""
    try:
        data = json.loads(data_json)
        return generate_market_report(data)
    except Exception as e:
        logger.error(f"Error in report gen: {e}")
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    # Run the server via stdio by default
    mcp.run()
