from datetime import datetime

from agent_cli import tools


def test_every_tool_schema_has_a_function():
    """Guards against adding a schema to TOOLS without registering it in FUNCTIONS, or the reverse."""
    assert {tool["function"]["name"] for tool in tools.TOOLS} == set(tools.FUNCTIONS)


def test_get_current_time():
    result = tools.get_current_time()

    assert result["success"] is True
    assert result["weekday"] == datetime.fromisoformat(result["iso"]).strftime("%A")


def test_execute_function_unknown_name():
    assert tools.execute_function("rm_rf", {}) == {"success": False, "error": "Unknown function: rm_rf"}


def test_execute_function_wrong_arguments():
    result = tools.execute_function("get_current_time", {"zone": "UTC"})

    assert result["success"] is False
    assert result["error"].startswith("Invalid arguments for get_current_time")


def test_execute_function_catches_tool_exceptions(monkeypatch):
    def broken(**_):
        raise ValueError("boom")

    monkeypatch.setitem(tools.FUNCTIONS, "get_current_time", broken)

    assert tools.execute_function("get_current_time", {}) == {"success": False, "error": "get_current_time failed: boom"}
