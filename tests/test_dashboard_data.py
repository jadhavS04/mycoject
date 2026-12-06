from dashboard.demo_data import get_dashboard_snapshot


def test_dashboard_snapshot_is_explicitly_simulated():
    snapshot = get_dashboard_snapshot()
    assert snapshot["simulation"] is True
    assert snapshot["audit_integrity"] is True


def test_dashboard_snapshot_contains_expected_agent_states():
    snapshot = get_dashboard_snapshot()
    statuses = {agent["status"] for agent in snapshot["agents"]}
    assert {"Active", "Contained", "Monitoring"} <= statuses


def test_dashboard_returns_independent_records():
    first = get_dashboard_snapshot()
    first["agents"][0]["status"] = "Changed"
    second = get_dashboard_snapshot()
    assert second["agents"][0]["status"] == "Active"


def test_each_event_has_required_display_fields():
    required = {"time", "agent", "event", "severity", "detail"}
    for event in get_dashboard_snapshot()["events"]:
        assert required <= event.keys()
