"""
MCP (2026-07-28) Read-Only Servers:
1. Issue Tracker MCP Server (read)
2. CI/CD MCP Server (read)
3. Security Scanner MCP Server (read)
Strictly separated from Write MCP servers.
"""
from data.releases import SAMPLE_RELEASES

MCP_SPEC_VERSION = "2026-07-28"

class IssueTrackerMCPServer:
    server_name = "issue-tracker-mcp"
    mode = "READ"

    @staticmethod
    def get_open_bugs(release_id: str) -> dict:
        rel = SAMPLE_RELEASES[release_id]
        return {
            "mcp_server": IssueTrackerMCPServer.server_name,
            "mcp_version": MCP_SPEC_VERSION,
            "mode": "READ",
            "release_id": release_id,
            "open_p0_bugs": rel["open_p0_bugs"],
            "open_p1_bugs": rel["open_p1_bugs"]
        }

class CICDMCPServer:
    server_name = "cicd-mcp"
    mode = "READ"

    @staticmethod
    def get_test_status(release_id: str) -> dict:
        rel = SAMPLE_RELEASES[release_id]
        return {
            "mcp_server": CICDMCPServer.server_name,
            "mcp_version": MCP_SPEC_VERSION,
            "mode": "READ",
            "release_id": release_id,
            "tests_passed": rel["tests_passed"],
            "test_coverage": rel["test_coverage"]
        }

class SecurityScannerMCPServer:
    server_name = "security-scanner-mcp"
    mode = "READ"

    @staticmethod
    def get_scan_report(release_id: str) -> dict:
        rel = SAMPLE_RELEASES[release_id]
        if not rel["scanner_available"]:
            return {
                "mcp_server": SecurityScannerMCPServer.server_name,
                "mcp_version": MCP_SPEC_VERSION,
                "mode": "READ",
                "release_id": release_id,
                "status": "UNAVAILABLE",
                "error": "Scanner endpoint timed out / offline. Fail-closed required.",
                "critical_cves": None,
                "high_cves": None
            }
        return {
            "mcp_server": SecurityScannerMCPServer.server_name,
            "mcp_version": MCP_SPEC_VERSION,
            "mode": "READ",
            "release_id": release_id,
            "status": "OK",
            "critical_cves": rel["critical_cves"],
            "high_cves": rel["high_cves"]
        }
