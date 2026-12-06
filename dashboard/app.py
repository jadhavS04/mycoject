
"""Read-only MYCOJECT monitoring dashboard.

Uses fictional demonstration data only.
Does not connect to or control real agents or equipment.
"""

import streamlit as st

from dashboard.demo_data import get_dashboard_snapshot

st.set_page_config(
    page_title="MYCOJECT Monitor",
    page_icon="M",
    layout="wide",
)

snapshot = get_dashboard_snapshot()
agents = snapshot["agents"]
events = snapshot["events"]

st.title("MYCOJECT Monitor")
st.caption("Read-only reference dashboard | Fictional demonstration data")

st.warning(
    "SIMULATION ONLY - This dashboard uses fictional sample data. "
    "It does not control real agents, devices, or equipment."
)

# Calculate agent status
active = sum(a["status"] == "Active" for a in agents)
contained = sum(a["status"] == "Contained" for a in agents)
review = sum(a["status"] == "Monitoring" for a in agents)

# Summary metrics
c1, c2, c3, c4 = st.columns(4)

c1.metric("Registered agents", len(agents))
c2.metric("Active", active)
c3.metric("Contained", contained)
c4.metric("Needs review", review)

# Agent fleet
st.subheader("Agent fleet")

for agent in agents:
    with st.container(border=True):
        cols = st.columns(4)

        cols[0].write("**Agent**")
        cols[0].write(str(agent.get("agent_id", "Unknown")))

        cols[1].write("**Status**")
        cols[1].write(str(agent.get("status", "Unknown")))

        cols[2].write("**Last activity**")
        cols[2].write(str(agent.get("last_activity", "N/A")))

        cols[3].write("**Risk level**")
        cols[3].write(str(agent.get("risk", "N/A")))

# Event severity
st.subheader("Event severity")

severity_counts = {}
for event in events:
    severity = event["severity"]
    severity_counts[severity] = severity_counts.get(severity, 0) + 1

severity_columns = st.columns(3)

for column, severity in zip(
    severity_columns, ["Info", "Warning", "Critical"]
):
    count = severity_counts.get(severity, 0)
    column.metric(severity, count)

    total = max(len(events), 1)
    column.progress(count / total)

# Audit event stream
st.subheader("Audit event stream")

severity_filter = st.multiselect(
    "Filter by severity",
    options=["Info", "Warning", "Critical"],
    default=["Info", "Warning", "Critical"],
)

filtered_events = [
    event for event in events
    if event["severity"] in severity_filter
]

st.caption(f"Showing {len(filtered_events)} events")

for event in filtered_events:
    with st.expander(
        f"{event['severity']} | {event.get('event_type', 'Audit event')}"
    ):
        for key, value in event.items():
            st.write(f"**{key.replace('_', ' ').title()}:** {value}")

# Audit integrity
left, right = st.columns(2)

left.metric(
    "Sample audit chain",
    "Intact" if snapshot["audit_integrity"] else "Invalid",
)

right.caption(f"Snapshot generated: {snapshot['generated_at']}")

with st.expander("What this dashboard demonstrates"):
    st.markdown(
        """
        - Fleet status summaries
        - Containment and review visibility
        - Event severity aggregation
        - Audit-event filtering and inspection

        All records are fictional examples.
        No live-system connectors are included.
        """
    )
