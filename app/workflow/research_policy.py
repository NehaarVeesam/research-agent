"""Bounded web investigation and compact evidence views; full traces stay intact."""

import re


def scope_plan(plan: dict, context: str) -> tuple[dict, list[str]]:
    """Adjust source wording for Wikipedia-only research and record the old text.

    "Look for official documentation" → "Look for available Wikipedia evidence"
    """
    if "Wikipedia articles only" not in context:
        return plan, []
    adjustments = []

    def constrain(text):
        pattern = (
            r"(?:official\s+(?:Python\s+)?documentation|primary\s+documentation"
            r"|official\s+sources?|primary\s+sources?)"
        )
        updated = re.sub(pattern, "available Wikipedia evidence", text, flags=re.I)
        if updated != text:
            adjustments.append(text)
        return updated
    scoped = {
        **plan,
        "tasks": [
            {
                "question": constrain(task["question"]),
                "coverage_criteria": [
                    constrain(criterion) for criterion in task["coverage_criteria"]
                ],
            }
            for task in plan["tasks"]
        ],
    }
    return scoped, adjustments


def completion_reserve(state: dict) -> int:
    """Reserve synthesis plus an estimate of verification batches (four claims each)."""
    if not state.get("verify_claims", False):
        return 2
    collected = sum(len(r.get("findings", [])) for r in state.get("task_results", {}).values())
    pending = sum(t["status"] in {"pending", "in_progress"} and
                  t["task_id"] not in state.get("task_results", {}) for t in state.get("tasks", []))
    expected = collected + 3 * pending
    return 2 + (expected + 3) // 4
