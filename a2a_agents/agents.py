"""
A2A (1.0) Inter-Agent Protocol:
- QA Agent (with Agent Card)
- Compliance Agent (with Agent Card, may return INPUT_REQUIRED to pause for more input)
Called through structured Task objects.
"""
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List

A2A_VERSION = "1.0"

@dataclass
class AgentCard:
    name: str
    protocol: str
    capabilities: List[str]
    endpoint: str

@dataclass
class A2ATask:
    task_id: str
    sender: str
    recipient: str
    payload: Dict[str, Any]
    status: str = "PENDING"
    result: Dict[str, Any] = field(default_factory=dict)

class QAAgent:
    card = AgentCard(
        name="qa-verdict-agent",
        protocol=f"A2A/{A2A_VERSION}",
        capabilities=["test_verification", "coverage_audit", "bug_gate"],
        endpoint="a2a://internal/qa-agent"
    )

    def handle_task(self, task: A2ATask) -> A2ATask:
        p = task.payload
        blockers = []
        if not p["tests_passed"]:
            blockers.append("CI/CD automated tests failed")
        if p["test_coverage"] < 85.0:
            blockers.append(f"Test coverage below 85% threshold ({p['test_coverage']:.1f}%)")
        if p["open_p0_bugs"] > 0:
            blockers.append(f"Open P0 bug(s): {p['open_p0_bugs']}")

        task.status = "COMPLETED"
        task.result = {
            "agent_card": self.card.name,
            "verdict": "PASS" if not blockers else "FAIL",
            "blockers": blockers
        }
        return task

class ComplianceAgent:
    card = AgentCard(
        name="compliance-verdict-agent",
        protocol=f"A2A/{A2A_VERSION}",
        capabilities=["freeze_window_check", "rollback_verification", "security_gate"],
        endpoint="a2a://internal/compliance-agent"
    )

    def handle_task(self, task: A2ATask) -> A2ATask:
        p = task.payload
        blockers = []

        # Pause for more input if rollback plan is missing
        if not p.get("rollback_plan", "").strip():
            task.status = "INPUT_REQUIRED"
            task.result = {
                "agent_card": self.card.name,
                "verdict": "PAUSE_INPUT_REQUIRED",
                "message": f"Owner '{p['owner']}' must supply a verified rollback plan.",
                "blockers": ["Missing rollback plan"]
            }
            return task

        if p.get("in_freeze_window", False):
            blockers.append(f"Deployment date falls inside change freeze window ({p.get('freeze_detail', '')})")

        if p.get("scanner_status") != "OK":
            blockers.append("Security scanner unavailable (fail-closed policy)")
        elif p.get("critical_cves", 0) > 0:
            blockers.append(f"Critical CVE(s) detected: {p['critical_cves']}")

        task.status = "COMPLETED"
        task.result = {
            "agent_card": self.card.name,
            "verdict": "PASS" if not blockers else "FAIL",
            "blockers": blockers
        }
        return task
