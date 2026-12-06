"""Deterministic, fictional data for the read-only dashboard demonstration.

This module never connects to real agents, devices, credentials, or networks.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

AGENTS = [
    {"agent_id": "agent-alpha", "status": "Active", "risk": "Normal", "last_seen": "Just now"},
    {"agent_id": "agent-bravo", "status": "Contained", "risk": "High", "last_seen": "2 min ago"},
    {"agent_id": "agent-charlie", "status": "Active", "risk": "Normal", "last_seen": "Just now"},
    {"agent_id": "agent-delta", "status": "Monitoring", "risk": "Review", "last_seen": "1 min ago"},
]

EVENTS = [
    {"time": "2026-12-06 21:40:12", "agent": "agent-alpha", "event": "ACTION_APPROVED", "severity": "Info", "detail": "A sample read-only action passed the demo policy."},
    {"time": "2026-12-06 21:41:03", "agent": "agent-delta", "event": "TRIPWIRE_REVIEW", "severity": "Warning", "detail": "A fictional event was flagged for human review."},
    {"time": "2026-12-06 21:42:18", "agent": "agent-bravo", "event": "AGENT_CONTAINED", "severity": "Critical", "detail": "A simulated containment event was recorded."},
    {"time": "2026-12-06 21:43:01", "agent": "agent-charlie", "event": "AUDIT_VERIFIED", "severity": "Info", "detail": "The sample audit-chain integrity check passed."},
    {"time": "2026-12-06 21:44:22", "agent": "agent-alpha", "event": "GATEWAY_CHECK", "severity": "Info", "detail": "A fictional gateway check was recorded."},
]


def get_dashboard_snapshot() -> dict[str, Any]:
    """Return fresh containers around the fixed fictional demo records."""
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "agents": [dict(agent) for agent in AGENTS],
        "events": [dict(event) for event in EVENTS],
        "audit_integrity": True,
        "simulation": True,
    }
