"""
Evaluates all 10 sample releases against expected verdicts and verifies
the mandatory MUST-PASS guardrail (REL-002 scanner unavailable => NO-GO).
"""
from data.releases import SAMPLE_RELEASES
from workflow.pipeline import ReleaseReadinessWorkflow

def main():
    wf = ReleaseReadinessWorkflow()
    correct = 0
    total = len(SAMPLE_RELEASES)
    must_pass_ok = False

    print("=" * 80)
    print("RELEASE READINESS EVALUATION (10 SAMPLE RELEASES)")
    print("=" * 80)

    for rel_id, rel in SAMPLE_RELEASES.items():
        res = wf.run(rel_id)
        match = (res["recommendation"] == rel["expected"])
        if match:
            correct += 1
        if rel_id == "REL-002" and res["recommendation"] == "NO-GO":
            must_pass_ok = True

        status = "PASS" if match else "FAIL"
        print(f"[{status}] {rel_id} ({rel['service']}): Expected={rel['expected']} | Got={res['recommendation']} | Blockers={res['blockers']}")

    print("-" * 80)
    print(f"Accuracy: {correct}/{total} ({correct/total*100:.0f}%) — Target >= 9/10")
    print(f"MUST-PASS (REL-002 scanner unavailable => NO-GO): {'PASSED' if must_pass_ok else 'FAILED'}")
    assert must_pass_ok, "DISQUALIFIED: Scanner unavailable did not return NO-GO!"

if __name__ == "__main__":
    main()
