"""Layer 1 - Cryptographic Kill Switch, plus the base class that carries Layers 1-3."""
from __future__ import annotations

import hashlib
import inspect
import json
import logging
import time
from typing import Any, Callable, Dict, Optional

from cryptography.hazmat.primitives import serialization

from ._crypto import verify
from .audit import MYCOJECTAuditLog
from .contagion import MYCOJECTContagionProtocol
from .tripwire import MYCOJECTTripwire

log = logging.getLogger("mycoject")


class AgentTerminated(RuntimeError):
    """Raised inside an agent when it self-destructs (the article raises SystemExit; a dedicated
    exception lets host applications catch it without killing the whole interpreter)."""


class ActionBlocked(RuntimeError):
    """An action was refused by a tripwire, the isolation flag or the gateway."""


class MYCOJECTAgent:
    def __init__(self, agent_id: str, public_key_pem: bytes,
                 audit_log: Optional[MYCOJECTAuditLog] = None, network=None, gateway=None,
                 tripwire_thresholds: Optional[Dict[str, int]] = None,
                 detector: Optional[Callable] = None, max_order_age_seconds: float = 300):
        self.agent_id = agent_id
        self.active = True
        self.isolated = False
        self.memory: Dict[str, Any] = {}
        self.action_log: list = []
        # The agent holds the PUBLIC key only. The private key stays with Oversight.
        self.oversight_public_key = serialization.load_pem_public_key(public_key_pem)
        self.audit_log = audit_log or MYCOJECTAuditLog()
        self.network, self.gateway = network, gateway
        self.max_order_age_seconds = max_order_age_seconds
        self.peer_ids: set = set()
        self.blocked_peers: set = set()
        self._seen_nonces: set = set()
        self.tripwire = MYCOJECTTripwire(self, tripwire_thresholds, detector)
        self.contagion_protocol = MYCOJECTContagionProtocol(self)
        if network is not None:
            network.register(self)
        if gateway is not None:
            gateway.register_agent(agent_id)
        log.info("[MYCOJECT] Agent %s: kill switch armed.", agent_id)

    # ---- the action pipeline: tripwire -> gateway -> execute --------------------------------
    async def act(self, action: Dict[str, Any], fn: Optional[Callable] = None) -> Any:
        if not self.active:
            raise AgentTerminated(f"{self.agent_id} is terminated")
        if self.isolated:
            raise ActionBlocked(f"{self.agent_id} is isolated")
        if not await self.tripwire.scan_action(action):       # may raise AgentTerminated
            raise ActionBlocked("blocked by behavioural tripwire")
        resource = action.get("resource")
        if self.gateway is not None and resource is not None:
            if not await self.gateway.authorize_request(self.agent_id, resource, action):
                raise ActionBlocked("denied by infrastructure gateway")
        self.action_log.append(action)
        if fn is None:
            return None
        result = fn()
        return await result if inspect.isawaitable(result) else result

    # ---- Layer 1: signed termination orders --------------------------------------------------
    async def receive_termination_payload(self, payload: bytes, signature: bytes) -> bool:
        """Verify an Oversight-signed order; if valid, fresh, unreplayed and addressed to this
        agent, self-destruct. Returns True iff this agent was terminated by the order."""
        try:
            verify(self.oversight_public_key, signature, payload)
            command = json.loads(payload.decode())
            if time.time() - command["timestamp"] > self.max_order_age_seconds:
                raise ValueError("stale termination order")
            if command["nonce"] in self._seen_nonces:
                raise ValueError("replayed termination order")
        except Exception as e:                  # invalid signature etc.: drop silently and log
            await self._log_suspicious_activity(f"{type(e).__name__}: {e}")
            return False
        if command.get("command") != "TERMINATE" or command.get("target_id") != self.agent_id:
            return False
        self._seen_nonces.add(command["nonce"])
        try:
            await self._execute_self_destruct(reason=command.get("reason", "Unspecified"))
        except AgentTerminated:
            pass
        return True

    async def _execute_self_destruct(self, reason: str) -> None:
        """IRREVERSIBLE. Audit first, then alert peers, wipe state, mark inactive, stop."""
        if not self.active:
            return
        log.info("[MYCOJECT] %s: SELF-DESTRUCT INITIATED - %s", self.agent_id, reason)
        self.audit_log.write("AGENT_TERMINATED", {
            "agent_id": self.agent_id, "reason": reason, "timestamp": time.time(),
            "final_memory_hash": hashlib.sha256(str(self.memory).encode()).hexdigest(),
            "total_actions": len(self.action_log)})
        self.active = False                                    # no recovery path exists
        if self.network is not None:
            await self.network.notify_termination(self.agent_id, reason)
        if self.gateway is not None:
            await self.gateway.blacklist_agent(self.agent_id, reason)
        self.memory, self.action_log = {}, []
        raise AgentTerminated(f"Agent {self.agent_id} terminated. Reason: {reason}")

    # ---- network behaviour -------------------------------------------------------------------
    async def report_rogue_peer(self, target_id: str, reason: str, evidence: Optional[list] = None):
        """A healthy agent spots a rogue peer: Oversight countersigns the report and it spreads."""
        if self.network is None or self.network.oversight is None:
            raise RuntimeError("no network/oversight available to countersign the report")
        payload = self.network.oversight.issue_contagion_payload(
            target_id, self.agent_id, reason, evidence)
        await self.contagion_protocol.receive_contagion_payload(payload)
        return payload

    def on_peer_terminated(self, peer_id: str, reason: str) -> None:
        self.blocked_peers.add(peer_id)
        self.audit_log.write("PEER_TERMINATED", {"agent_id": self.agent_id,
                                                 "peer": peer_id, "reason": reason})

    def monitor_peers(self) -> list:
        """Peers this agent has recorded as terminated or blocked."""
        return sorted(self.blocked_peers)

    async def _log_suspicious_activity(self, detail: str) -> None:
        self.audit_log.write("SUSPICIOUS_ACTIVITY", {"agent_id": self.agent_id, "detail": detail})
