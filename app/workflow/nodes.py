"""Build the research plan and select the next task from shared state."""

import json
import logging
from collections.abc import Callable

import requests
from pydantic import ValidationError

from app.planning.planner import generate_plan
from app.planning.tasks import initialize_tasks
from app.workflow.research_policy import completion_reserve, scope_plan
from app.workflow.state import ResearchState

logger = logging.getLogger(__name__)


def make_planner_node(
    model_call: Callable[[list[dict], list[dict]], dict],
):
    """Capture a model function and return a node that plans research.

    state["question"] → generate_plan() → scope_plan() → initialize_tasks()
      ├── plan → objective, task questions, and coverage criteria
      ├── tasks → task_001 pending, task_002 pending, ...
      └── messages → a new message with the plan for later research
    """

    async def planner_node(state: ResearchState) -> dict:
        if state["model_count"] >= state["max_model_calls"]:
            logger.info("Planning stopped: model-call budget exhausted.")
            return {
                "status": "budget_exhausted",
                "result": {
                    "status": "budget_exhausted",
                    "reason": "max_model_calls",
                },
            }

        next_count = state["model_count"] + 1
        logger.info("Planning research (model call %s/%s)...", next_count, state["max_model_calls"])

        try:
            plan = await generate_plan(
                question=state["question"],
                model_call=model_call,
                research_context=state.get("research_context"),
            )
        except (
            requests.RequestException,
            ValidationError,
            ValueError,
            KeyError,
            IndexError,
        ) as exc:
            logger.warning("Planning failed (%s).", type(exc).__name__)
            return {
                "model_count": next_count,
                "status": "failed",
                "result": {
                    "status": "failed",
                    "reason": "planning_failed",
                    "error": str(exc),
                },
            }

        plan_data = plan.model_dump()
        plan_data, adjustments = scope_plan(plan_data, state.get("research_context", ""))
        if adjustments:
            logger.warning(
                "Scoped %s plan fields to the configured retrieval provider.", len(adjustments)
            )
        plan = type(plan).model_validate(plan_data)
        traced_tasks = initialize_tasks(plan)
        logger.info("Plan ready: %s research tasks.", len(plan.tasks))
        return {
            "model_count": next_count,
            "plan": plan_data,
            "plan_scope_adjustments": adjustments,
            "tasks": [
                task.model_dump() for task in traced_tasks
            ],
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Use the following generated research plan as "
                        "guidance for investigating my original question. "
                        "The plan is not evidence or completed research. "
                        "Record gaps when the available sources cannot "
                        "answer a task.\n\n"
                        + json.dumps(plan_data)
                    ),
                }
            ],
        }

    return planner_node

def select_task_node(state: ResearchState) -> dict:
    """Keep the active task or prepare the next pending task for research.

    Given task_001 pending and task_002 pending, return updates for
      ├── tasks → task_001 in_progress, task_002 pending
      ├── active_task_id = "task_001"
      ├── latest_reply = None
      └── messages → task_001's question and criteria for the next model call
    """
    tasks = state.get("tasks")

    if not tasks:
        raise ValueError("Task selection requires initialized tasks.")

    if (
        state.get("bounded_web")
        and state["max_model_calls"] - state["model_count"] <= completion_reserve(state)
    ):
        remaining = [t for t in tasks if t["status"] in {"pending", "in_progress"}]
        if remaining:
            logger.warning(
                "Reserving synthesis capacity; %s tasks remain unresolved.", len(remaining)
            )
            results = dict(state.get("task_results", {}))
            for task in remaining:
                results.setdefault(task["task_id"], {
                    "task_id": task["task_id"],
                    "findings": [],
                    "evidence_gaps": [
                        "Research stopped to reserve synthesis capacity: " + task["question"]
                    ],
                })
            return {
                "tasks": [{**task, "status": "unresolved"} if task in remaining else task
                          for task in tasks],
                "task_results": results,
                "active_task_id": None,
            }

    # Re-entering selection must not start another task while one is active.
    active_tasks = [
        task for task in tasks
        if task["status"] == "in_progress"
    ]

    if len(active_tasks) > 1:
        raise ValueError("Sequential research allows only one active task.")

    if active_tasks:
        return {
            "active_task_id": active_tasks[0]["task_id"],
        }

    for index, task in enumerate(tasks):
        if task["status"] != "pending":
            continue

        # Create updated records instead of mutating the incoming state.
        updated_tasks = [dict(item) for item in tasks]
        updated_tasks[index]["status"] = "in_progress"

        task_guidance = {
            "task_id": task["task_id"],
            "question": task["question"],
            "coverage_criteria": task["coverage_criteria"],
        }

        logger.info("Selected research task: %s.", task["task_id"])

        return {
            "tasks": updated_tasks,
            "active_task_id": task["task_id"],
            "latest_reply": None,
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Investigate the following task within the original "
                        "research objective. Focus your next research actions "
                        "on its coverage criteria. Treat the task as instructions "
                        "for investigation, not as factual evidence.\n\n"
                        + json.dumps(task_guidance)
                    ),
                }
            ],
        }

    # No pending or in-progress tasks remain.
    # This does not establish that research succeeded.
    return {
        "active_task_id": None,
    }
