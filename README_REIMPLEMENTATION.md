# Rebuild the research agent one module at a time

The goal is to reconstruct the tracked project from `main` in small commits on an initially empty `dev` branch. Copy the source as written. Each module is a reading and assembly checkpoint, so partial modules can refer to code scheduled for a later commit. The exercises use source inspection and Git comparisons. They require no imports, application runs, API calls, examples, or test runs.

The module numbers follow `research_agent_learning_roadmap.md`. The original notes under `docs/modules/` use a 15-module sequence, so their numbers sometimes differ. All source references below use `main` at `c95f1d754c4af5a6f33a46b8479ac15d51f6dce8` so each lesson stays the same even if `main` moves.

## Working through a piece

1. Open the stated excerpt from the pinned commit. Read the inputs, the output, and the caller before copying the next excerpt.
2. For a shared file like `app/agent.py` or `app/workflow/nodes.py`, add only the current piece in its original position. Read imports alongside their first use. Use the exact original import order and spacing when the file is complete. The assembly order below is the order to study and add pieces, while the pinned source defines their final positions.
3. Inspect the staged diff before each module commit. When a file is complete, restore its exact tracked version from the pinned commit to normalize the index and worktree. Review the staged diff again before committing. Any checks and examples listed in a module are copied as source.

Run the following PowerShell commands from the `dev` checkout. The starter commit provides `.gitignore`, `README.md`, `requirements.txt`, and this guide. `git show` can read the pinned source from this checkout while you add the rest of the files.

```powershell
$source = 'c95f1d754c4af5a6f33a46b8479ac15d51f6dce8'

# Read lines 16–21 for piece 1A.
git show "${source}:app/agent.py" | Select-Object -Skip 15 -First 6

# Copy completed whole files for a piece. The files are staged too.
git restore --source=$source --staged --worktree -- .env.example app/__init__.py

# Review your module and commit when its pieces have been added.
git diff --cached --stat
git diff --cached
git commit -m "Module 01: add configuration and Python agent foundations"
```

For manually assembled excerpts, stage the edited paths with `git add -- <paths>`. For a file that spans modules, reserve the whole-file `git restore` until its last piece. If you want the remote history as you go, push each finished module with `git push -u origin dev` on the first push and `git push` thereafter.

## Module 01 — Configuration, local search, and the model call

**1A · Configuration.** Copy `.env.example` and `app/__init__.py` whole. Start `app/agent.py` with the source imports for `os`, `Path`, and `load_dotenv`, then add lines 16–21 from the pinned source. These lines locate the repo root, load the local environment, and provide the model endpoint, name, and optional key.

```python
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")
BASE_URL = os.environ["QWEN_BASE_URL"].rstrip("/")
MODEL = os.environ["QWEN_MODEL"]
API_KEY = os.getenv("QWEN_API_KEY", "")
```

**1B · Local sources.** Build `app/search.py` from `DOCUMENTS`, then `search_sources()`, then `read_source()` in lines 1–26, 28–44, and 46 onward. Follow one `source_id` from ranked search result to full document.

**1C · Model request.** In `app/agent.py`, add the `requests` import and read `call_model()` in two pieces. Lines 23–41 build the headers and request body. Lines 43–54 send the request and extract the model reply and usage. Trace how supplying tools changes the request. Read the rest of `app/agent.py` in Modules 2–3.

## Module 02 — Report schemas and citation validation

- **2A.** Copy `app/schemas.py` in the order `EvidenceReference` → `Finding` → `ResearchReport`. Follow how one quote is nested in a finding and then in the report.
- **2B.** Copy `app/validation.py`. Follow how `validate_evidence_references()` uses the recorded read results to check source IDs and exact quotes. Copy `checks/__init__.py` and `checks/check_validation.py` as reading examples.
- **2C.** In `app/agent.py`, add the imports for JSON, asyncio, `ValidationError`, `ResearchReport`, and `validate_evidence_references`. Work through the `run_research_loop()` prompt and model-call section (lines 57–99), then its answer branch (lines 100–147). The function signature refers to the MCP `Client` added in Module 3. Follow the path from model text to parsed report to evidence validation.

## Module 03 — MCP and research tools

- **3A.** Copy `app/retrieval/__init__.py` and `app/retrieval/settings.py`. Build `app/retrieval/web.py` in three pieces: HTML extraction and URL handling, `WebSources` setup and search, and `_fetch()` / `read_source()`. Follow the source identifier and metadata from discovery to cached reads. The MCP server imports the web backend even when a particular run uses the local corpus.
- **3B.** Copy `app/mcp_server.py` and `app/mcp_tools.py`. Read the server tool registration, then `discover_model_tools()`, then `execute_mcp_tool()`. Follow a tool name from discovery through argument parsing to the decoded MCP result.
- **3C.** Finish `app/agent.py`. Add the remaining imports, then add the assistant/tool message exchange, trace updates, and budget-exhausted return (lines 148–187), `run_agent()` (lines 189–217), and the CLI block (line 219 onward). Reconcile the complete file against the pinned source. Copy `checks/check_agent.py`, `checks/check_mcp.py`, and `checks/check_web_live.py`. The full graph and web integration checks arrive with the graph runner.

## Module 04 — LangGraph foundations

- **4A.** Copy `examples/__init__.py`, `examples/python_closure.py`, and `examples/check_graph.py`. Read the closure first, then trace the example graph through state, nodes, condition, and edges.
- **4B.** Copy `app/workflow/__init__.py` and `app/workflow/state.py`. Identify the append reducers for `messages` and `trace`, the fields nodes replace, and the fields later modules use.
- **4C.** Start `app/workflow/routing.py` with its imports, `route_after_model()`, and `route_after_tools()`. Copy `checks/check_routing.py`. In `app/workflow/graph.py`, read the `build_research_graph()` signature and `StateGraph(ResearchState)` line as a preview. The exact graph builder is assembled in Module 8, once its nodes and routes have been introduced.

## Module 05 — Plan, initialize, and select tasks

- **5A.** Copy `app/planning/__init__.py` and `app/planning/schemas.py`. Read `PlannedTask` before `ResearchPlan`. Each task gets a question and concrete coverage criteria.
- **5B.** Build `app/planning/planner.py` in two pieces. Read `generate_plan()` through prompt construction, then the model call and validation of the returned plan. Copy `examples/preview_plan.py`, `checks/check_plan_schema.py`, and `checks/check_planner.py`.
- **5C.** Copy `app/planning/tasks.py`. Follow `initialize_tasks()` from plan entries to numbered `TrackedTask` records with pending status. Start `app/workflow/research_policy.py` with its source header and `scope_plan()` for the planner's web-context adjustments.
- **5D.** Start `app/workflow/nodes.py` with `make_planner_node()` (line 197) and `select_task_node()` (line 495), retaining their source imports and original positions as more functions arrive. Add `route_after_planner()` and `route_after_selection()` to `app/workflow/routing.py`. Copy `checks/check_tasks.py` and `checks/check_task_selection.py`. Follow the plan through `tasks` and `active_task_id` to the selected task's initial messages.

## Module 06 — Execute, collect, repair, and assess

- **6A.** Copy `app/planning/results.py`. Add `make_model_node()` and `make_tool_node()` to `app/workflow/nodes.py`. Continue `app/workflow/research_policy.py` with `relevant_passages()`, `web_messages()`, and `completion_reserve()`. Add `checks/check_model_node.py`, `checks/check_tool_node.py`, and `checks/check_research_policy.py`.
- **6B.** Add `collect_task_result_node()` and `make_task_repair_node()` to `app/workflow/nodes.py`, plus `route_after_collection()` and `route_after_repair()` to `app/workflow/routing.py`. Follow valid results, malformed JSON eligible for one repair attempt per task, and evidence validation errors. Add `checks/check_task_result.py` and `checks/check_task_collection.py`.
- **6C.** Copy `app/planning/coverage.py`. Read the assessment schemas and validation before the model-driven assessor. Add `make_coverage_node()` and `route_after_assessment()`. Copy `checks/check_coverage.py` and `checks/check_coverage_assessor.py`.

## Module 07 — Synthesize, validate, and verify claims

- **7A.** Add `make_synthesis_node()` and `validate_report_node()` to `app/workflow/nodes.py`, plus `route_after_synthesis()` to `app/workflow/routing.py`. Both shared files can now be reconciled with the pinned source. Copy `checks/check_synthesis.py` and `checks/check_report_node.py`. Trace how per-task results feed the report and how the report's citations are checked against the trace.
- **7B.** Copy `app/verification/__init__.py`, then `app/verification/claims.py`, `app/verification/node.py`, and `app/verification/runner.py`. Read assessment schemas and prompts, then the graph node, then the saved-report verification entry point. The entry point uses the run artifacts added in Module 9. Copy `checks/check_claim_verification.py`.

## Module 08 — Follow-up and complete graph wiring

- **8A.** Build `app/planning/followup.py` in order: `followup_targets()`, `finished_followup_history()`, `schedule_followup_node()`, and `route_after_followup()`. Trace when the graph schedules its one targeted follow-up cycle and when it stops.
- **8B.** Build `app/workflow/graph.py` inside `build_research_graph()` in its original source order. First copy the imports, signature, and builder. Then read node registrations in lines 42–52, the `START`, planner, and selection edges in lines 54–70, the execution and assessment branches in lines 72–104, and the synthesis, verification, follow-up edges, and compile call from line 106 onward. Reconcile the whole file and copy `checks/check_followup.py`.

## Module 09 — Run integration, saved output, and SQLite recovery

- **9A.** Copy `app/workflow/artifacts.py`. In `app/workflow/runner.py`, add the imports and setup, then `initial_messages()`, then `run_graph_agent()`. Read how the runner connects MCP discovery, graph inputs, budgets, and results. Add `source_inventory()` and `run_saved_research()` to follow the trace into saved reports and inventories.
- **9B.** Build `app/workflow/persistent.py` in three pieces: atomic writes and the single-writer lock, `RequestJournal`, and checkpoint inspection plus `run_checkpointed_research()`. Read how SQLite graph state, the journal, and the MCP source store fit together. Finish `app/workflow/runner.py` with its CLI block at line 258, then reconcile the whole file.
- **9C.** Copy `checks/check_run_artifacts.py`, `checks/check_persistence.py`, `checks/checkpoint_worker.py`, `checks/check_graph_agent.py`, `checks/check_web_retrieval.py`, and `checks/check_web_graph.py`. Copy `examples/result1.json` as an existing result example.

## Module 10 — Evaluation and final repository parity

- **10A.** Copy `app/evaluation/__init__.py`, `benchmarks/research_v1.json`, `app/evaluation/dataset.py`, and `app/evaluation/mcp_server.py`. Follow a benchmark case from the frozen dataset into the fixture tools.
- **10B.** Copy `app/evaluation/systems.py` and `app/evaluation/grading.py`. Trace the retrieval baseline and graph variants before reading the independent grading and citation metrics.
- **10C.** Build `app/evaluation/runner.py` in three pieces: usage and aggregation helpers, `run_benchmark()`, and the CLI block. Copy `checks/check_evaluation.py` and the tracked files under `docs/evaluation/` and `docs/modules/`.

After committing the last module, compare the committed project files with the pinned source. The command skips this guide, which is an extra file on `dev`. It should print no diff and return exit code `0`.

```powershell
git diff --exit-code $source HEAD -- . ':(exclude)README_REIMPLEMENTATION.md'
```
