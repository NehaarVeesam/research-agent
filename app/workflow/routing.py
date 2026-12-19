"""Choose the next research node after a model or tool call."""

from typing import Literal

from app.workflow.state import ResearchState

def route_after_model(
    state: ResearchState,
) -> Literal["stop", "tools", "collect"]:
    """Route a running workflow to tools for requests or to collect for an answer."""
    if state["status"] != "running":
        return "stop"

    reply = state["latest_reply"]

    if reply is None:
        raise ValueError("Model routing requires a model response.")

    if reply.get("tool_calls"):
        return "tools"

    return "collect"


def route_after_tools(
    state: ResearchState,
) -> Literal["stop", "model"]:
    """Return to the model after a tool call while the workflow is running."""
    if state["status"] != "running":
        return "stop"

    return "model"
