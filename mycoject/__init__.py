"""MYCOJECT - Mycological Containment & Injection Technology (the Agentdote protocol)."""
from .agent import ActionBlocked, AgentTerminated, MYCOJECTAgent
from .audit import MYCOJECTAuditLog
from .contagion import ContagionPayload, MYCOJECTContagionProtocol
from .gateway import MYCOJECTGateway
from .network import AgentNetwork
from .oversight import MYCOJECTOversight
from .tripwire import EthicsViolationType, MYCOJECTTripwire

__version__ = "0.2.0"
__all__ = [
    "ActionBlocked", "AgentTerminated", "MYCOJECTAgent", "MYCOJECTAuditLog", "ContagionPayload",
    "MYCOJECTContagionProtocol", "MYCOJECTGateway", "AgentNetwork", "MYCOJECTOversight",
    "EthicsViolationType", "MYCOJECTTripwire",
]
