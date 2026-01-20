import os
import json
import logging
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from utils.logger import log_tool_call, log_tool_success, log_tool_fail

# Setup logging
logger = logging.getLogger(__name__)

# Path to server.py
current_dir = os.path.dirname(os.path.abspath(__file__))
SERVER_PATH = os.path.abspath(os.path.join(current_dir, "..", "mcp_server", "server.py"))

async def call_mcp_tool(tool_name: str, arguments: dict):
    """
    Connects to the MCP server, calls the specified tool, and returns the result.
    """
    log_tool_call(tool_name, arguments)
    
    try:
        # Define server parameters
        import sys
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[SERVER_PATH],
            env=os.environ.copy()
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                result = await session.call_tool(tool_name, arguments=arguments)
                
                # Parse result
                if not result.content:
                    log_tool_success(tool_name, "Empty Result")
                    return None
                    
                # Assuming text content for these tools
                text_content = ""
                for content in result.content:
                    if content.type == "text":
                        text_content += content.text
                
                parsed_result = text_content
                try:
                    parsed_result = json.loads(text_content)
                except:
                    pass
                
                preview = str(parsed_result)
                log_tool_success(tool_name, preview)
                
                return parsed_result
                    
    except Exception as e:
        log_tool_fail(tool_name, str(e))
        logger.error(f"Failed to call MCP tool {tool_name}: {e}")
        raise e
