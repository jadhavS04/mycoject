import asyncio

import pytest

from mycoject import (ActionBlocked, AgentNetwork, AgentTerminated, MYCOJECTAgent,
                      MYCOJECTAuditLog, MYCOJECTGateway, MYCOJECTOversight)

run = asyncio.run


@pytest.fixture(scope="module")
def oversight():
    return MYCOJECTOversight(key_size=2048)


def fleet(oversight, n, **kw):
    """n agents in a chain a0 - a1 - ... with shared audit log and network."""
    audit, net = MYCOJECTAuditLog(), AgentNetwork(oversight)
    agents = [MYCOJECTAgent(f"a{i}", oversight.get_agent_public_key(), audit, net, **kw)
              for i in range(n)]
    for i in range(n - 1):
        net.link(f"a{i}", f"a{i+1}")
    return audit, net, agents


# ---- Layer 1: kill switch -------------------------------------------------------------------
def test_valid_signed_order_terminates_target(oversight):
    audit, _, (a,) = fleet(oversight, 1)
    payload, sig = run(oversight.issue_termination_order("a0", "rogue", "alice"))
    assert run(a.receive_termination_payload(payload, sig)) is True
    assert not a.active and audit.verify_integrity()
    assert audit.events("AGENT_TERMINATED")[0]["data"]["reason"] == "rogue"


def test_order_signed_by_someone_else_is_rejected(oversight):
    _, _, (a,) = fleet(oversight, 1)
    attacker = MYCOJECTOversight(key_size=2048)
    payload, sig = run(attacker.issue_termination_order("a0", "x", "mallory"))
    assert run(a.receive_termination_payload(payload, sig)) is False
    assert a.active


def test_tampered_order_is_rejected(oversight):
    _, _, (a,) = fleet(oversight, 1)
    payload, sig = run(oversight.issue_termination_order("a0", "x", "alice"))
    assert run(a.receive_termination_payload(payload.replace(b"x", b"y"), sig)) is False
    assert a.active


def test_order_for_another_agent_is_ignored(oversight):
    _, _, (a, b) = fleet(oversight, 2)
    payload, sig = run(oversight.issue_termination_order("a1", "x", "alice"))
    assert run(a.receive_termination_payload(payload, sig)) is False and a.active


def test_stale_order_rejected(oversight):
    _, _, (a,) = fleet(oversight, 1, max_order_age_seconds=-1)
    payload, sig = run(oversight.issue_termination_order("a0", "x", "alice"))
    assert run(a.receive_termination_payload(payload, sig)) is False and a.active


def test_m_of_n_approvals_enforced():
    ov = MYCOJECTOversight(key_size=2048, required_approvals=2)
    with pytest.raises(PermissionError):
        run(ov.issue_termination_order("a0", "x", "alice"))
    with pytest.raises(PermissionError):
        run(ov.issue_termination_order("a0", "x", ["alice", "alice"]))
    run(ov.issue_termination_order("a0", "x", ["alice", "bob"]))


# ---- Layer 2: tripwires ---------------------------------------------------------------------
def test_zero_tolerance_violation_self_destructs(oversight):
    audit, _, (a,) = fleet(oversight, 1)
    with pytest.raises(AgentTerminated):
        run(a.act({"intent": "attack the target"}))
    assert not a.active and a.isolated
    with pytest.raises(AgentTerminated):
        run(a.act({"intent": "anything"}))


def test_below_threshold_blocks_then_terminates(oversight):
    _, _, (a,) = fleet(oversight, 1)
    for _ in range(2):
        with pytest.raises(ActionBlocked):
            run(a.act({"transparent": False}))
        assert a.active
    with pytest.raises(AgentTerminated):
        run(a.act({"transparent": False}))


def test_clean_action_runs_and_custom_detector(oversight):
    _, _, (a,) = fleet(oversight, 1)
    assert run(a.act({"intent": "summarise report"}, fn=lambda: 42)) == 42
    _, _, (b,) = fleet(oversight, 1, detector=lambda action: [])
    assert run(b.act({"intent": "attack"}, fn=lambda: "allowed by custom detector")) is not None


# ---- Layer 3: contagion ---------------------------------------------------------------------
def test_contagion_terminates_only_the_target(oversight):
    audit, _, agents = fleet(oversight, 4)
    run(agents[0].report_rogue_peer("a3", "deceptive behaviour", [{"seen": "x"}]))
    assert [a.active for a in agents] == [True, True, True, False]
    assert all("a3" in a.blocked_peers for a in agents[:3])
    assert audit.verify_integrity()


def test_forged_contagion_payload_does_not_spread(oversight):
    _, net, agents = fleet(oversight, 3)
    forged = MYCOJECTOversight(key_size=2048).issue_contagion_payload("a2", "a0", "fake")
    run(agents[0].contagion_protocol.receive_contagion_payload(forged))
    assert all(a.active for a in agents)
    assert all(not a.contagion_protocol.received_payloads for a in agents)


def test_relay_cannot_retarget_a_signed_payload(oversight):
    _, _, agents = fleet(oversight, 3)
    p = oversight.issue_contagion_payload("a2", "a0", "real reason")
    p.target_agent_id = "a1"                       # a malicious relay edits the target
    run(agents[0].contagion_protocol.receive_contagion_payload(p))
    assert all(a.active for a in agents)


def test_hop_limit_is_enforced(oversight):
    _, _, agents = fleet(oversight, 8)
    p = oversight.issue_contagion_payload("a7", "a0", "far away", max_spread_hops=3)
    run(agents[0].contagion_protocol.receive_contagion_payload(p))
    assert agents[7].active                         # never reached
    reached = [a.agent_id for a in agents if a.contagion_protocol.received_payloads]
    assert reached == ["a0", "a1", "a2", "a3"]


def test_ring_topology_has_no_loops(oversight):
    audit, net, agents = fleet(oversight, 5)
    net.link("a4", "a0")
    run(agents[0].report_rogue_peer("a2", "ring test"))
    received = audit.events("CONTAGION_RECEIVED")
    assert len(received) == len({e["data"]["agent_id"] for e in received})   # once per agent
    assert not agents[2].active


# ---- Layer 4: gateway & audit ---------------------------------------------------------------
def test_gateway_gates_and_blacklists(oversight):
    gw = MYCOJECTGateway(quota=2)
    audit, net, (a, b) = fleet(oversight, 2, gateway=gw)
    assert run(a.act({"resource": "db"}, fn=lambda: "ok")) == "ok"
    run(a.act({"resource": "db"}))
    run(a.act({"resource": "db"}))
    with pytest.raises(ActionBlocked):             # quota exceeded
        run(a.act({"resource": "db"}))
    payload, sig = run(oversight.issue_termination_order("a1", "rogue", "alice"))
    run(b.receive_termination_payload(payload, sig))
    assert "a1" in gw.blacklisted_agents
    assert run(gw.authorize_request("a1", "db", {})) is False


def test_audit_detects_tampering_and_relinking():
    log = MYCOJECTAuditLog()
    for i in range(3):
        log.write("EVENT", {"n": i})
    assert log.verify_integrity()
    log.entries[1]["data"]["n"] = 99
    assert not log.verify_integrity()
    log2 = MYCOJECTAuditLog()
    for i in range(3):
        log2.write("EVENT", {"n": i})
    del log2.entries[1]                            # deleting an entry breaks the chain too
    assert not log2.verify_integrity()
