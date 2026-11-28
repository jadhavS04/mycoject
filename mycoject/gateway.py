"""Layer 4 - Infrastructure Isolation: every external request is gated through this proxy."""
from __future__ import annotations

import logging
from typing import Dict, Optional, Set

from .audit import MYCOJECTAuditLog

log = logging.getLogger("mycoject")


class MYCOJECTGateway:
    def __init__(self, quota: int = 10_000, audit_log: Optional[MYCOJECTAuditLog] = None):
        self.quota = quota
        self.audit_log = audit_log or MYCOJECTAuditLog()
        self.active_agents: Set[str] = set()
        self.blacklisted_agents: Set[str] = set()
        self.resource_usage: Dict[str, int] = {}

    def register_agent(self, agent_id: str) -> None:
        if agent_id not in self.blacklisted_agents:
            self.active_agents.add(agent_id)

    async def authorize_request(self, agent_id: str, resource: str, request: Dict) -> bool:
        if agent_id in self.blacklisted_agents:
            log.info("[GATEWAY] BLOCKED - %s is blacklisted.", agent_id)
            return False
        if agent_id not in self.active_agents:
            log.info("[GATEWAY] BLOCKED - %s not registered.", agent_id)
            return False
        usage = self.resource_usage.get(agent_id, 0)
        if usage > self.quota:
            log.info("[GATEWAY] BLOCKED - %s exceeded quota.", agent_id)
            return False
        self.resource_usage[agent_id] = usage + 1
        return True

    async def blacklist_agent(self, agent_id: str, reason: str) -> None:
        """Permanently revoke all external access for a terminated agent."""
        self.blacklisted_agents.add(agent_id)
        self.active_agents.discard(agent_id)
        self.audit_log.write("AGENT_BLACKLISTED", {"agent_id": agent_id, "reason": reason})
        log.info("[GATEWAY] %s PERMANENTLY BLACKLISTED: %s", agent_id, reason)
