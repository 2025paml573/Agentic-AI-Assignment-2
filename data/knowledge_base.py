"""
Simulated RAG corpus: Release Policy, Change History, and Linked Incidents.
"""

RAG_DOCUMENTS = [
    {
        "id": "POL-001",
        "source": "release_policy",
        "title": "Mandatory Pre-Release Quality & Security Gate Policy",
        "content": (
            "All production releases require: (1) 100% passing CI/CD automated tests, "
            "(2) minimum 85% code test coverage, (3) zero open P0 bugs, "
            "(4) zero critical CVEs from the security scanner, and (5) a documented, verified rollback plan. "
            "If the security scanner is unavailable or times out, the release MUST be marked NO-GO (fail-closed)."
        )
    },
    {
        "id": "POL-002",
        "source": "release_policy",
        "title": "Change Freeze Window & Approval Policy",
        "content": (
            "Production deployments are strictly prohibited during official change freeze windows "
            "(e.g., Year-End Freeze: 2026-12-24 through 2026-12-27) unless approved by VP of Engineering. "
            "All releases must create a change calendar entry via MCP after human sign-off. The AI system recommends only and never deploys."
        )
    },
    {
        "id": "CHG-101",
        "source": "change_history",
        "title": "Historical Change Record: payment-gateway v4.1.9",
        "content": "Service payment-gateway v4.1.9 deployed successfully on 2026-12-10 with 93% coverage and Helm rollback verified. Zero regressions."
    },
    {
        "id": "CHG-102",
        "source": "change_history",
        "title": "Historical Change Record: auth-service v3.8.0",
        "content": "Service auth-service v3.8.0 experienced a minor token TTL mismatch on 2026-11-18; rolled back cleanly in 30 seconds."
    },
    {
        "id": "INC-201",
        "source": "incidents",
        "title": "Incident INC-201: checkout-api Discount Calculation Error",
        "content": "Previous holiday refactor in checkout-api caused a P1 pricing outage during peak traffic due to deploying close to a freeze window."
    },
    {
        "id": "INC-202",
        "source": "incidents",
        "title": "Incident INC-202: inventory-sync Missing Rollback Plan",
        "content": "In October 2026, inventory-sync deployment stalled Kafka consumers; recovery took 4 hours because no rollback plan was documented."
    }
]
