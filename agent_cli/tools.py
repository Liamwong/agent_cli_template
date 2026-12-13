"""The agent's tools. To add one: write the function, add its schema to TOOLS, and register it in FUNCTIONS.

Every tool returns a dict with a `success` key. Errors come back as {"success": False, "error": "..."}
so the model can read them and recover; tools should not raise.
"""

from datetime import datetime
from typing import Any, Dict


# ---------------------------------------------------------------------------
# Tool functions
# ---------------------------------------------------------------------------


def get_current_time() -> Dict[str, Any]:
    """Local date and time. Placeholder tool: replace it with your own."""
    now = datetime.now().astimezone()
    return {"success": True, "iso": now.isoformat(timespec="seconds"), "weekday": now.strftime("%A")}


# ---------------------------------------------------------------------------
# Tool definitions (OpenAI function-calling format)
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local date, time and weekday.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        },
    },
]

FUNCTIONS = {
    "get_current_time": get_current_time,
}


def execute_function(function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Dispatch a tool call. Never raises: errors are returned to the model."""
    func = FUNCTIONS.get(function_name)
    if func is None:
        return {"success": False, "error": f"Unknown function: {function_name}"}
    try:
        return func(**arguments)
    except TypeError as e:
        return {"success": False, "error": f"Invalid arguments for {function_name}: {e}"}
    except Exception as e:
        return {"success": False, "error": f"{function_name} failed: {e}"}
