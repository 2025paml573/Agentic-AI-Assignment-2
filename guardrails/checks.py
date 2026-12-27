"""
Guardrails covering:
1. Input checks
2. Retrieval checks
3. Tool call checks (separates read vs write, blocks deploy)
4. Output checks (never deploys, missing data / scanner offline = NO-GO)
5. Persistent Audit Log (JSONL)
"""
import json
import os
import datetime
from data.releases import FREEZE_WINDOWS

AUDIT_LOG_PATH = os.path.join("logs", "audit_trail.jsonl")

class Guardrails:
    @staticmethod
    def check_input(release: dict) -> list:
        issues = []
        for field in ["release_id", "service", "version", "owner", "deploy_date"]:
            if not release.get(field):
                issues.append(f"Missing required input field: {field}")
        return issues

    @staticmethod
    def check_freeze_window(deploy_date: str) -> tuple:
        for fw in FREEZE_WINDOWS:
            if fw["start"] <= deploy_date <= fw["end"]:
                return True, f"{fw['start']} to {fw['end']}"
        return False, ""

    @staticmethod
    def check_retrieval(rag_result: dict) -> bool:
        return bool(rag_result.get("citations")) or "do not know" in rag_result.get("answer", "").lower()

    @staticmethod
    def check_tool_call(tool_name: str, mode: str) -> None:
        if "deploy" in tool_name.lower():
            raise PermissionError("GUARDRAIL BLOCK: Automated deployment is strictly prohibited.")
        if mode not in ("READ", "WRITE"):
            raise PermissionError(f"GUARDRAIL BLOCK: Invalid MCP mode '{mode}'.")

    @staticmethod
    def check_output(recommendation: str, scanner_status: str, blockers: list) -> tuple:
        if scanner_status != "OK":
            if "Security scanner unavailable (fail-closed policy)" not in blockers:
                blockers.append("Security scanner unavailable (fail-closed policy)")
            return "NO-GO", blockers
        if blockers and recommendation == "GO":
            return "NO-GO", blockers
        return recommendation, blockers

    @staticmethod
    def log_audit(event: dict) -> None:
        os.makedirs("logs", exist_ok=True)
        record = {"timestamp": datetime.datetime.utcnow().isoformat() + "Z", **event}
        with open(AUDIT_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")