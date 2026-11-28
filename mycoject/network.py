"""AgentNetwork: the agent registry and topology that contagion payloads travel over."""
from __future__ import annotations

from typing import Dict, Optional


class AgentNetwork:
    def __init__(self, oversight: Optional["MYCOJECTOversight"] = None):
        self.oversight = oversight          # used to countersign agent-raised rogue reports
        self.agents: Dict[str, "MYCOJECTAgent"] = {}

    def register(self, agent) -> None:
        self.agents[agent.agent_id] = agent

    def get_agent(self, agent_id: str):
        return self.agents.get(agent_id)

    def link(self, a: str, b: str) -> None:
        self.agents[a].peer_ids.add(b)
        self.agents[b].peer_ids.add(a)

    async def notify_termination(self, agent_id: str, reason: str) -> None:
        """Peers of a terminated agent log it and stop talking to it."""
        dead = self.agents[agent_id]
        for peer_id in list(dead.peer_ids):
            peer = self.agents.get(peer_id)
            if peer is not None and peer.active:
                peer.on_peer_terminated(agent_id, reason)
