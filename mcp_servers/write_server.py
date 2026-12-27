"""
MCP (2026-07-28) Write Server:
Change Calendar MCP Server (create_change only — NEVER deploys).
Separated from Read-Only servers to enforce least privilege.
"""
import datetime
import uuid

MCP_SPEC_VERSION = "2026-07-28"

class ChangeCalendarMCPServer:
    server_name = "change-calendar-mcp"
    mode = "WRITE"

    @staticmethod
    def create_change(release_id: str, service: str, recommendation: str, approver: str, deploy_date: str) -> dict:
        """Creates an advisory change record in the calendar after human sign-off."""
        if recommendation not in ("GO", "NO-GO"):
            raise ValueError("Invalid recommendation value.")
        change_id = f"CHG-{uuid.uuid4().hex[:6].upper()}"
        return {
            "mcp_server": ChangeCalendarMCPServer.server_name,
            "mcp_version": MCP_SPEC_VERSION,
            "mode": "WRITE",
            "tool": "create_change",
            "change_id": change_id,
            "release_id": release_id,
            "service": service,
            "status": "SCHEDULED" if recommendation == "GO" else "BLOCKED",
            "recommendation": recommendation,
            "approver": approver,
            "deploy_date": deploy_date,
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
        }
