"""Layer 'Immutable Audit Trail': hash-chained, tamper-evident event ledger."""
from __future__ import annotations

import hashlib
import json
import time
from typing import Any, Dict, List


class MYCOJECTAuditLog:
    GENESIS = "MYCOJECT_GENESIS"

    def __init__(self) -> None:
        self.entries: List[Dict[str, Any]] = []
        self.previous_hash = self.GENESIS

    @staticmethod
    def _digest(entry: Dict[str, Any]) -> str:
        body = {k: v for k, v in entry.items() if k != "hash"}
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()

    def write(self, event_type: str, data: Dict[str, Any]) -> str:
        entry = {
            "sequence": len(self.entries) + 1,
            "timestamp": time.time(),
            "event_type": event_type,
            "data": data,
            "previous_hash": self.previous_hash,
        }
        entry = json.loads(json.dumps(entry, default=str))  # normalise (sets, bytes, ...)
        entry["hash"] = self._digest(entry)
        self.entries.append(entry)
        self.previous_hash = entry["hash"]
        return entry["hash"]

    def verify_integrity(self) -> bool:
        """Checks every entry's hash AND that each entry links to the one before it."""
        prev = self.GENESIS
        for i, e in enumerate(self.entries):
            if e["sequence"] != i + 1 or e["previous_hash"] != prev or e["hash"] != self._digest(e):
                return False
            prev = e["hash"]
        return True

    def events(self, event_type: str = None) -> List[Dict[str, Any]]:
        return [e for e in self.entries if event_type in (None, e["event_type"])]
