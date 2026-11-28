"""The Oversight Command Center: sole holder of the private key; signs every kill order."""
from __future__ import annotations

import hashlib
import time
import json
from typing import Dict, Iterable, List, Optional, Tuple, Union

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from ._crypto import sign
from .contagion import ContagionPayload


class MYCOJECTOversight:
    def __init__(self, key_size: int = 4096, required_approvals: int = 1):
        """key_size=4096 matches the article; use 2048 for fast tests/demos.
        required_approvals > 1 enforces M-of-N human authorisation of every order."""
        self.private_key = rsa.generate_private_key(public_exponent=65537, key_size=key_size)
        self.public_key = self.private_key.public_key()
        self.required_approvals = required_approvals

    def get_agent_public_key(self) -> bytes:
        """Distribute to every agent at initialisation. Agents never see the private key."""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

    def _check_approvals(self, authorized_by: Union[str, Iterable[str]]) -> List[str]:
        approvers = [authorized_by] if isinstance(authorized_by, str) else list(authorized_by)
        unique = sorted(set(approvers))
        if len(unique) < self.required_approvals:
            raise PermissionError(
                f"{len(unique)} distinct approval(s), {self.required_approvals} required")
        return unique

    async def issue_termination_order(
        self, agent_id: str, reason: str, authorized_by: Union[str, Iterable[str]]
    ) -> Tuple[bytes, bytes]:
        approvers = self._check_approvals(authorized_by)
        payload = json.dumps({
            "command": "TERMINATE",
            "target_id": agent_id,
            "reason": reason,
            "authorized_by": approvers,
            "timestamp": time.time(),
            "nonce": hashlib.sha256(f"{agent_id}{time.time()}".encode()).hexdigest(),
        }).encode()
        return payload, sign(self.private_key, payload)

    def issue_contagion_payload(
        self, target_agent_id: str, issuer_agent_id: str, reason: str,
        evidence: Optional[List[Dict]] = None, max_spread_hops: int = 5,
        authorized_by: Union[str, Iterable[str]] = "oversight",
    ) -> ContagionPayload:
        """Oversight countersigns a rogue-agent report so that it may spread through the network."""
        self._check_approvals(authorized_by)
        p = ContagionPayload(target_agent_id=target_agent_id, issuer_agent_id=issuer_agent_id,
                             reason=reason, violation_evidence=evidence or [],
                             max_spread_hops=max_spread_hops)
        p.oversight_signature = sign(self.private_key, p.signed_bytes())
        return p
