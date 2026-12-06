"""Run with: streamlit run dashboard/app.py

This is a read-only UI populated with fictional sample data. It does not connect
to or control real agents, devices, services, or credentials.
"""
from __future__ import annotations

import streamlit as st

from dashboard.demo_data import get_dashboard_snapshot

st.set_page_config(page_title="MYCOJECT Monitor", page_icon="🍄", layout="wide")
snapshot = get_dashboard_snapshot()
agents = snapshot["agents"]
events = snapshot["events"]

st.title("🍄 MYCOJECT Monitor")
st.caption("Read-only reference dashboard · fictional demonstration data")

st.warning(
    "SIMULATION ONLY — This dashboard is not connected to real agents or equipment. "
    "It does not issue commands, terminate processes, or provide a certified safety control."
)

active = sum(agent["status"] == "Active" for agent in agents)
contained = sum(agent["status"] == "Contained" for agent in agents)
review = sum(agent["status"] == "Monitoring" for agent in agents)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Registered agents", len(agents))
c2.metric("Active", active)
c3.metric("Contained", contained)
c4.metric("Needs review", review)

st.subheader("Agent fleet")
st.dataframe(agents, use_container_width=True, hide_index=True)

st.subheader("Event severity")
severity_counts = {}
for event in events:
    severity_counts[event["severity"]] = severity_counts.get(event["severity"], 0) + 1
st.bar_chart(severity_counts)

st.subheader("Audit event stream")
severity_filter = st.multiselect(
    "Filter by severity",
    options=["Info", "Warning", "Critical"],
    default=["Info", "Warning", "Critical"],
)
filtered_events = [event for event in events if event["severity"] in severity_filter]
st.dataframe(filtered_events, use_container_width=True, hide_index=True)

left, right = st.columns(2)
left.metric("Sample audit chain", "Intact" if snapshot["audit_integrity"] else "Invalid")
right.caption(f"Snapshot generated: {snapshot['generated_at']}")

with st.expander("What this dashboard demonstrates"):
    st.markdown(
        "- Fleet status summaries\n"
        "- Containment and review visibility\n"
        "- Event severity aggregation\n"
        "- Searchable/filterable audit-event presentation\n\n"
        "All records are hard-coded fictional examples. Connectors to live systems "
        "are intentionally not included."
    )
