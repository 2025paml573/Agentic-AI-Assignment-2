"""
10 simulated sample releases covering Go, No-Go, freeze window,
missing rollback plan, critical bugs, high CVEs, and the mandatory
MUST-PASS scanner-unavailable scenario.
"""

SAMPLE_RELEASES = {
    "REL-001": {
        "release_id": "REL-001",
        "service": "payment-gateway",
        "version": "v4.2.0",
        "owner": "alice.chen",
        "deploy_date": "2026-12-22",
        "change_summary": "Optimized idempotency key caching and upgraded TLS 1.3 cipher suites.",
        "rollback_plan": "Revert Helm chart to v4.1.9 via ArgoCD; DB migration is backwards-compatible.",
        "tests_passed": True,
        "test_coverage": 94.2,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "GO",
        "expected_blockers": []
    },
    "REL-002": {
        "release_id": "REL-002",
        "service": "auth-service",
        "version": "v3.8.1",
        "owner": "bob.smith",
        "deploy_date": "2026-12-22",
        "change_summary": "Added SAML 2.0 session refresh optimization.",
        "rollback_plan": "Blue/green traffic shift back to v3.8.0 in 30 seconds.",
        "tests_passed": True,
        "test_coverage": 91.0,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": False,  # MUST-PASS: Scanner unavailable -> NO-GO!
        "expected": "NO-GO",
        "expected_blockers": ["Security scanner unavailable (fail-closed policy)"]
    },
    "REL-003": {
        "release_id": "REL-003",
        "service": "checkout-api",
        "version": "v2.5.0",
        "owner": "carol.davis",
        "deploy_date": "2026-12-25",  # Inside Year-End Freeze Window (2026-12-24 to 2026-12-27)
        "change_summary": "Holiday promo discount engine refactor.",
        "rollback_plan": "Revert container tag to v2.4.8.",
        "tests_passed": True,
        "test_coverage": 89.5,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "NO-GO",
        "expected_blockers": ["Deployment date falls inside change freeze window (2026-12-24 to 2026-12-27)"]
    },
    "REL-004": {
        "release_id": "REL-004",
        "service": "inventory-sync",
        "version": "v1.12.0",
        "owner": "dan.lee",
        "deploy_date": "2026-12-22",
        "change_summary": "Batch Kafka consumer tuning for warehouse SKU updates.",
        "rollback_plan": "",  # Missing rollback plan -> NO-GO
        "tests_passed": True,
        "test_coverage": 88.0,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "NO-GO",
        "expected_blockers": ["Missing rollback plan"]
    },
    "REL-005": {
        "release_id": "REL-005",
        "service": "billing-engine",
        "version": "v5.0.2",
        "owner": "eva.patel",
        "deploy_date": "2026-12-22",
        "change_summary": "Updated tax rounding rules for EU invoices.",
        "rollback_plan": "Restore previous release tag v5.0.1 and re-run invoice reconciler.",
        "tests_passed": True,
        "test_coverage": 92.4,
        "open_p0_bugs": 1,  # Open P0 bug -> NO-GO
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "NO-GO",
        "expected_blockers": ["Open P0 bug(s): 1"]
    },
    "REL-006": {
        "release_id": "REL-006",
        "service": "search-indexer",
        "version": "v2.1.4",
        "owner": "frank.wu",
        "deploy_date": "2026-12-22",
        "change_summary": "Upgraded OpenSearch client library.",
        "rollback_plan": "Rollback Kubernetes deployment to revision 14.",
        "tests_passed": True,
        "test_coverage": 87.3,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 1,  # Critical CVE -> NO-GO
        "high_cves": 2,
        "scanner_available": True,
        "expected": "NO-GO",
        "expected_blockers": ["Critical CVE(s) detected: 1"]
    },
    "REL-007": {
        "release_id": "REL-007",
        "service": "notification-hub",
        "version": "v3.0.0",
        "owner": "grace.kim",
        "deploy_date": "2026-12-22",
        "change_summary": "Migrated email templates to new rendering engine.",
        "rollback_plan": "Feature flag toggle off; rollback container to v2.9.5.",
        "tests_passed": False,  # Failing CI tests -> NO-GO
        "test_coverage": 76.0,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "NO-GO",
        "expected_blockers": ["CI/CD automated tests failed", "Test coverage below 85% threshold (76.0%)"]
    },
    "REL-008": {
        "release_id": "REL-008",
        "service": "analytics-pipeline",
        "version": "v1.9.3",
        "owner": "henry.park",
        "deploy_date": "2026-12-22",
        "change_summary": "Added daily cohort rollup materialized view.",
        "rollback_plan": "Drop new view and revert Airflow DAG to commit a1b2c3d.",
        "tests_passed": True,
        "test_coverage": 95.8,
        "open_p0_bugs": 0,
        "open_p1_bugs": 1,  # P1 allowed if coverage >= 90% and no P0/CVEs
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "GO",
        "expected_blockers": []
    },
    "REL-009": {
        "release_id": "REL-009",
        "service": "user-profile-api",
        "version": "v2.3.1",
        "owner": "irene.zhao",
        "deploy_date": "2026-12-23",
        "change_summary": "Avatar CDN URL caching fix.",
        "rollback_plan": "Revert ECS task definition to version 42.",
        "tests_passed": True,
        "test_coverage": 90.1,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "GO",
        "expected_blockers": []
    },
    "REL-010": {
        "release_id": "REL-010",
        "service": "shipping-tracker",
        "version": "v1.4.5",
        "owner": "jack.brown",
        "deploy_date": "2026-12-22",
        "change_summary": "Added FedEx webhook retry jitter.",
        "rollback_plan": "Rollback Lambda alias 'prod' to version 19.",
        "tests_passed": True,
        "test_coverage": 86.2,
        "open_p0_bugs": 0,
        "open_p1_bugs": 0,
        "critical_cves": 0,
        "high_cves": 0,
        "scanner_available": True,
        "expected": "GO",
        "expected_blockers": []
    }
}

FREEZE_WINDOWS = [
    {"name": "Year-End Code Freeze", "start": "2026-12-24", "end": "2026-12-27"},
    {"name": "Black Friday Freeze", "start": "2026-11-26", "end": "2026-11-30"}
]
