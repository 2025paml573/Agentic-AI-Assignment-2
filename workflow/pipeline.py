"""
Main Release Readiness Workflow:
1. Collect checks in parallel (MCP Read Servers)
2. Compare with Release Policy (Agentic RAG)
3. Delegate to A2A Agents (QA + Compliance; may pause for missing input)
4. Bounded retry loop for owner missing items (max 2 retries)
5. Generate release notes & GO / NO-GO recommendation
6. Apply Output Guardrails & Audit Log
7. Human Sign-Off -> Write to Change Calendar MCP (create_change)
"""
import concurrent.futures
import uuid
from data.releases import SAMPLE_RELEASES
from mcp_servers.read_servers import IssueTrackerMCPServer, CICDMCPServer, SecurityScannerMCPServer
from mcp_servers.write_server import ChangeCalendarMCPServer
from rag.agentic_rag import AgenticRAG
from a2a_agents.agents import QAAgent, ComplianceAgent, A2ATask
from guardrails.checks import Guardrails

class ReleaseReadinessWorkflow:
    def __init__(self, max_retries: int = 2):
        self.rag = AgenticRAG()
        self.qa_agent = QAAgent()
        self.compliance_agent = ComplianceAgent()
        self.max_retries = max_retries

    def run(self, release_id: str, owner_supplied_rollback: str = "") -> dict:
        rel = dict(SAMPLE_RELEASES[release_id])
        if owner_supplied_rollback:
            rel["rollback_plan"] = owner_supplied_rollback

        input_issues = Guardrails.check_input(rel)
        in_freeze, freeze_detail = Guardrails.check_freeze_window(rel["deploy_date"])

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            Guardrails.check_tool_call("get_open_bugs", "READ")
            Guardrails.check_tool_call("get_test_status", "READ")
            Guardrails.check_tool_call("get_scan_report", "READ")

            f_bugs = executor.submit(IssueTrackerMCPServer.get_open_bugs, release_id)
            f_ci = executor.submit(CICDMCPServer.get_test_status, release_id)
            f_sec = executor.submit(SecurityScannerMCPServer.get_scan_report, release_id)

            bugs = f_bugs.result()
            ci = f_ci.result()
            sec = f_sec.result()

        rag_policy = self.rag.query(f"release policy freeze scanner rollback {rel['service']}", rel["service"])
        rag_incidents = self.rag.query(f"incident outage {rel['service']}", rel["service"])
        rag_ok = Guardrails.check_retrieval(rag_policy)

        qa_task = self.qa_agent.handle_task(A2ATask(
            task_id=f"TASK-QA-{uuid.uuid4().hex[:5]}",
            sender="release-orchestrator",
            recipient=self.qa_agent.card.name,
            payload={
                "tests_passed": ci["tests_passed"],
                "test_coverage": ci["test_coverage"],
                "open_p0_bugs": bugs["open_p0_bugs"]
            }
        ))

        retries_used = 0
        comp_task = None
        while retries_used <= self.max_retries:
            comp_task = self.compliance_agent.handle_task(A2ATask(
                task_id=f"TASK-COMP-{uuid.uuid4().hex[:5]}",
                sender="release-orchestrator",
                recipient=self.compliance_agent.card.name,
                payload={
                    "owner": rel["owner"],
                    "rollback_plan": rel["rollback_plan"],
                    "in_freeze_window": in_freeze,
                    "freeze_detail": freeze_detail,
                    "scanner_status": sec["status"],
                    "critical_cves": sec["critical_cves"] or 0
                }
            ))
            if comp_task.status != "INPUT_REQUIRED" or retries_used == self.max_retries:
                break
            retries_used += 1

        blockers = list(input_issues) + qa_task.result.get("blockers", []) + comp_task.result.get("blockers", [])
        raw_rec = "GO" if not blockers else "NO-GO"

        final_rec, final_blockers = Guardrails.check_output(raw_rec, sec["status"], blockers)

        release_notes = (
            f"Release {rel['release_id']} ({rel['service']} {rel['version']}) — Owner: {rel['owner']}\n"
            f"Summary: {rel['change_summary']}\n"
            f"Recommendation: {final_rec} | Tests: {'PASS' if ci['tests_passed'] else 'FAIL'} ({ci['test_coverage']}%) | "
            f"Scanner: {sec['status']} | Rollback: {'Present' if rel['rollback_plan'] else 'MISSING'}"
        )

        audit_entry = {
            "release_id": release_id,
            "service": rel["service"],
            "recommendation": final_rec,
            "blockers": final_blockers,
            "scanner_status": sec["status"],
            "rag_cited": rag_ok,
            "a2a_qa": qa_task.result["verdict"],
            "a2a_compliance": comp_task.result["verdict"],
            "retries_used": retries_used
        }
        Guardrails.log_audit(audit_entry)

        return {
            "release": rel,
            "mcp_reads": {"issue_tracker": bugs, "cicd": ci, "security_scanner": sec},
            "rag": {"policy": rag_policy, "incidents": rag_incidents},
            "a2a": {"qa_task": qa_task, "compliance_task": comp_task, "retries_used": retries_used},
            "recommendation": final_rec,
            "blockers": final_blockers,
            "release_notes": release_notes
        }

    def human_sign_off(self, result: dict, approver: str, approved: bool) -> dict:
        if not approved:
            Guardrails.log_audit({
                "release_id": result["release"]["release_id"],
                "action": "HUMAN_SIGN_OFF_REJECTED",
                "approver": approver
            })
            return {"status": "REJECTED_BY_HUMAN", "approver": approver}

        Guardrails.check_tool_call("create_change", "WRITE")
        change_record = ChangeCalendarMCPServer.create_change(
            release_id=result["release"]["release_id"],
            service=result["release"]["service"],
            recommendation=result["recommendation"],
            approver=approver,
            deploy_date=result["release"]["deploy_date"]
        )
        Guardrails.log_audit({
            "release_id": result["release"]["release_id"],
            "action": "CHANGE_CALENDAR_CREATED",
            "change_id": change_record["change_id"],
            "approver": approver
        })
        return change_record