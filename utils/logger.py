import sys
import datetime
from typing import Optional

# ANSI Colors
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"

# Emojis
ICONS = {
    "start": "🚀",
    "success": "✅",
    "fail": "❌",
    "info": "ℹ️",
    "search": "🔍",
    "fetch": "🌐",
    "process": "⚙️",
    "extract": "🧩",
    "score": "🎯",
    "report": "📝",
    "agent": "🤖",
    "tool": "🛠️"
}

def get_timestamp():
    return datetime.datetime.now().strftime("%H:%M:%S")

def print_styled(message: str, color: str = WHITE, bold: bool = False, icon: str = ""):
    style = color
    if bold:
        style += BOLD
    
    icon_str = f"{icon} " if icon else ""
    timestamp = f"{CYAN}[{get_timestamp()}]{RESET} "
    
    print(f"{timestamp}{style}{icon_str}{message}{RESET}")
    sys.stdout.flush()

def log_agent_start(agent_name: str, task: str):
    print_styled(f"{agent_name}: {task}", color=MAGENTA, bold=True, icon=ICONS["agent"])

def log_tool_call(tool_name: str, args: dict):
    # Truncate long args for readability
    args_str = str(args)
    if len(args_str) > 100:
        args_str = args_str[:97] + "..."
    print_styled(f"Calling Tool: {tool_name} {CYAN}({args_str})", color=BLUE, icon=ICONS["tool"])

def log_tool_success(tool_name: str, result_preview: str = ""):
    if len(result_preview) > 50:
        result_preview = result_preview[:47] + "..."
    msg = f"Tool {tool_name} succeeded"
    if result_preview:
        msg += f": {result_preview}"
    print_styled(msg, color=GREEN, icon=ICONS["success"])

def log_tool_fail(tool_name: str, error: str):
    print_styled(f"Tool {tool_name} failed: {error}", color=RED, bold=True, icon=ICONS["fail"])

def log_section(title: str):
    print("\n")
    print_styled(f"=== {title} ===", color=YELLOW, bold=True, icon=ICONS["start"])
    print("-" * 50)

def log_info(message: str):
    print_styled(message, color=WHITE, icon=ICONS["info"])
