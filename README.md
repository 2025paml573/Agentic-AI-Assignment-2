# Release Readiness & Change Approval System (Assignment 2)

## Architecture Overview
- **Workflow (`workflow/pipeline.py`):** Parallel MCP read collection, Agentic RAG policy comparison, A2A agent verdicts with bounded retry loop, generated release notes, and human sign-off before writing to the Change Calendar.
- **Agentic RAG (`rag/agentic_rag.py`):** Source selection (`release_policy`, `change_history`, `incidents`), relevance grading, bounded query rewriting, and explicit citations or "I do not know".
- **MCP (2026-07-28):** Strictly separated **Read** servers (`issue-tracker-mcp`, `cicd-mcp`, `security-scanner-mcp`) and **Write** server (`change-calendar-mcp` with `create_change`). Never deploys.
- **A2A (1.0):** `QAAgent` and `ComplianceAgent` with explicit `AgentCard`s communicating via `A2ATask`; `ComplianceAgent` pauses with `INPUT_REQUIRED` if a rollback plan is missing.
- **Guardrails (`guardrails/checks.py`):** Input, retrieval, tool-call, and output checks plus persistent `logs/audit_trail.jsonl`. Enforces freeze windows and the **MUST-PASS** rule: *scanner unavailable = NO-GO*.

## Run Instructions (PyCharm)
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run 10-release evaluation & MUST-PASS check:
   ```bash
   python run_tests.py
   ```
3. Launch the Streamlit UI:
   ```bash
   streamlit run app.py
   ```
