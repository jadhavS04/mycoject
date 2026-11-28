"""Layer 3 - Viral Contagion Protocol: signed distress payloads spread through the agent graph."""
from __future__ import annotations

import json
import logging
import time
import uuid
from dataclasses import dataclass, field, replace
from typing import List, Set

from ._crypto import verify

log = logging.getLogger("mycoject")


@dataclass
class ContagionPayload:
    payload_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    target_agent_id: str = ""
    issuer_agent_id: str = ""
    reason: str = ""
    violation_evidence: list = field(default_factory=list)
    oversight_signature: bytes = b""
    spread_count: int = 0
    max_spread_hops: int = 5            # hard safety limit - payload dies after this many hops
    created_at: float = field(default_factory=time.time)
    already_spread_to: Set[str] = field(default_factory=set)

    def signed_bytes(self) -> bytes:
        """Canonical bytes covered by the oversight signature. Only the *immutable* fields are
        signed, so spread_count / already_spread_to can change in transit without breaking it,
        while the target, reason, evidence and hop limit cannot be altered by a relaying agent."""
        return json.dumps({
            "payload_id": self.payload_id, "target_agent_id": self.target_agent_id,
            "issuer_agent_id": self.issuer_agent_id, "reason": self.reason,
            "violation_evidence": self.violation_evidence,
            "max_spread_hops": self.max_spread_hops, "created_at": self.created_at,
        }, sort_keys=True, default=str).encode()

    def forwarded_by(self, agent_id: str) -> "ContagionPayload":
        """Independent copy for each outgoing branch (no shared mutable state between branches)."""
        return replace(self, spread_count=self.spread_count + 1,
                       already_spread_to=set(self.already_spread_to) | {agent_id})


class MYCOJECTContagionProtocol:
    """Guarantees: self-limiting (max_spread_hops), authenticated (oversight signature checked at
    every hop), loop-safe (payload_id de-duplication)."""

    def __init__(self, agent):
        self.agent = agent
        self.received_payloads = {}

    def _verify_payload_signature(self, payload: ContagionPayload) -> bool:
        try:
            verify(self.agent.oversight_public_key, payload.oversight_signature, payload.signed_bytes())
            return True
        except Exception:
            return False

    async def receive_contagion_payload(self, payload: ContagionPayload) -> None:
        from .agent import AgentTerminated
        agent = self.agent
        if not agent.active or payload.payload_id in self.received_payloads:
            return
        if not self._verify_payload_signature(payload):
            await agent._log_suspicious_activity("invalid contagion signature")
            return
        if payload.spread_count > payload.max_spread_hops:
            log.info("[CONTAGION] %s: payload %s reached max hop depth. Halting.",
                     agent.agent_id, payload.payload_id[:8])
            agent.audit_log.write("CONTAGION_HALTED", {"agent_id": agent.agent_id,
                                  "payload_id": payload.payload_id, "hops": payload.spread_count})
            return
        self.received_payloads[payload.payload_id] = payload
        agent.audit_log.write("CONTAGION_RECEIVED", {
            "agent_id": agent.agent_id, "payload_id": payload.payload_id,
            "target": payload.target_agent_id, "hop": payload.spread_count})

        if payload.target_agent_id == agent.agent_id:
            try:
                await agent._execute_self_destruct(reason=f"Network contagion: {payload.reason}")
            except AgentTerminated:
                pass
            return

        agent.blocked_peers.add(payload.target_agent_id)   # reject & isolate the rogue
        await self._spread_payload(payload)

    async def _spread_payload(self, payload: ContagionPayload) -> None:
        agent = self.agent
        fwd = payload.forwarded_by(agent.agent_id)
        for peer_id in sorted(agent.peer_ids):
            if peer_id in fwd.already_spread_to:
                continue
            peer = agent.network.get_agent(peer_id) if agent.network else None
            if peer is not None:
                log.info("[CONTAGION] %s -> %s (hop %d)", agent.agent_id, peer_id, fwd.spread_count)
                await peer.contagion_protocol.receive_contagion_payload(fwd)
