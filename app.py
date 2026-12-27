import streamlit as st
import pandas as pd
import json
import os
from data.releases import SAMPLE_RELEASES
from workflow.pipeline import ReleaseReadinessWorkflow
from guardrails.checks import AUDIT_LOG_PATH

st.set_page_config(page_title="Release Readiness & Change Approval", layout="wide")
st.title("Release Readiness & Change Approval System")
st.caption("Parallel MCP Read Checks • Agentic RAG • A2A QA/Compliance Agents • Guardrails • Human Sign-Off")

wf = ReleaseReadinessWorkflow()

with st.sidebar:
    st.header("Release Selection")
    selected_id = st.selectbox(
        "Choose Sample Release (10 Scenarios)",
        list(SAMPLE_RELEASES.keys()),
        format_func=lambda k: f"{k} — {SAMPLE_RELEASES[k]['service']} ({SAMPLE_RELEASES[k]['expected']})"
    )
    approver_name = st.text_input("Human Approver Name", value="release-manager")
    st.divider()
    st.markdown("**Quick Batch Test**")
    if st.button("Run All 10 Releases Evaluation"):
        rows = []
        correct = 0
        for rid, rel in SAMPLE_RELEASES.items():
            r = wf.run(rid)
            ok = r["recommendation"] == rel["expected"]
            if ok:
                correct += 1
            rows.append({
                "Release": rid,
                "Service": rel["service"],
                "Expected": rel["expected"],
                "Predicted": r["recommendation"],
                "Match": "Yes" if ok else "No",
                "Blockers": "; ".join(r["blockers"]) or "None"
            })
        st.session_state["batch_df"] = pd.DataFrame(rows)
        st.session_state["batch_score"] = f"{correct}/10"

if "batch_df" in st.session_state:
    st.subheader(f"10-Release Benchmark Results — Accuracy: {st.session_state['batch_score']}")
    st.dataframe(st.session_state["batch_df"], use_container_width=True, hide_index=True)
    st.divider()

rel = SAMPLE_RELEASES[selected_id]
st.subheader(f"Inspecting {selected_id}: {rel['service']} {rel['version']}")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Deploy Date", rel["deploy_date"])
c2.metric("Tests Passed", "Yes" if rel["tests_passed"] else "No")
c3.metric("Coverage", f"{rel['test_coverage']}%")
c4.metric("Scanner Status", "ONLINE" if rel["scanner_available"] else "UNAVAILABLE")

owner_rollback = ""
if not rel["rollback_plan"]:
    owner_rollback = st.text_input("A2A Pause Input (Optional): Supply missing rollback plan from owner")

if st.button("Run Release Readiness Workflow", type="primary"):
    st.session_state["last_result"] = wf.run(selected_id, owner_supplied_rollback=owner_rollback)

if "last_result" in st.session_state and st.session_state["last_result"]["release"]["release_id"] == selected_id:
    res = st.session_state["last_result"]

    if res["recommendation"] == "GO":
        st.success(f"### Recommendation: GO — Zero Blockers Found")
    else:
        st.error(f"### Recommendation: NO-GO — {len(res['blockers'])} Blocker(s)")
        for b in res["blockers"]:
            st.write(f"- {b}")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Parallel MCP Read Servers (2026-07-28)")
        st.json(res["mcp_reads"])
        st.markdown("#### Agentic RAG Evidence & Citations")
        st.write(f"**Source Chosen:** `{res['rag']['policy']['source_chosen']}` | **Grade:** `{res['rag']['policy']['grade']}`")
        st.info(res["rag"]["policy"]["answer"])
        st.caption(f"Citations: {', '.join(res['rag']['policy']['citations'])}")

    with col_b:
        st.markdown("#### A2A Agent Verdicts (1.0)")
        st.write(f"**QA Agent:** `{res['a2a']['qa_task'].status}` → `{res['a2a']['qa_task'].result['verdict']}`")
        st.write(f"**Compliance Agent:** `{res['a2a']['compliance_task'].status}` → `{res['a2a']['compliance_task'].result['verdict']}` (Retries: {res['a2a']['retries_used']})")
        st.markdown("#### Generated Release Notes")
        st.code(res["release_notes"])

    st.divider()
    st.markdown("#### Human Sign-Off & Change Calendar MCP Write (`create_change`)")
    sc1, sc2 = st.columns(2)
    if sc1.button("Approve Sign-Off & Log to Change Calendar"):
        change_rec = wf.human_sign_off(res, approver_name, approved=True)
        st.success(f"Created Change Record via MCP Write Server: `{change_rec['change_id']}` (Status: {change_rec['status']})")
        st.json(change_rec)
    if sc2.button("Reject Sign-Off"):
        rej = wf.human_sign_off(res, approver_name, approved=False)
        st.warning(f"Sign-off rejected by {approver_name}. Logged to audit trail.")

if os.path.exists(AUDIT_LOG_PATH):
    with st.expander("View Persistent Audit Trail (`logs/audit_trail.jsonl`)"):
        with open(AUDIT_LOG_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()[-10:]
        for line in reversed(lines):
            st.code(line.strip())
