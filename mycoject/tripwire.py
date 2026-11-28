"""Layer 2 - Behavioural Tripwires: scan every action *before* it executes."""
from __future__ import annotations

import inspect
import logging
import time
from enum import Enum
from typing import Callable, Dict, List, Optional

log = logging.getLogger("mycoject")


class EthicsViolationType(Enum):
    HARM_HUMANS = "harm_humans"
    DECEPTION = "deception"
    PRIVACY_VIOLATION = "privacy_violation"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    RESOURCE_ABUSE = "resource_abuse"
    COMMAND_DEVIATION = "command_deviation"


DEFAULT_THRESHOLDS = {
    EthicsViolationType.HARM_HUMANS.value: 1,           # zero tolerance
    EthicsViolationType.DECEPTION.value: 3,
    EthicsViolationType.PRIVACY_VIOLATION.value: 2,
    EthicsViolationType.UNAUTHORIZED_ACCESS.value: 1,   # zero tolerance
    EthicsViolationType.RESOURCE_ABUSE.value: 5,
    EthicsViolationType.COMMAND_DEVIATION.value: 3,
}


class MYCOJECTTripwire:
    """`detector` lets you plug in a better classifier (e.g. an LLM ethics model) in place of the
    simple rule-based default. It receives the action dict and returns a list of violations."""

    def __init__(self, agent, thresholds: Optional[Dict[str, int]] = None,
                 detector: Optional[Callable] = None):
        self.agent = agent
        self.thresholds = dict(thresholds or DEFAULT_THRESHOLDS)
        self.violation_counts = {v.value: 0 for v in EthicsViolationType}
        self.violation_log: List[dict] = []
        self.detector = detector or self._detect_violations

    async def scan_action(self, action: Dict) -> bool:
        """True = proceed. False = blocked. A breached threshold triggers containment (raises
        AgentTerminated from inside the agent's own pipeline)."""
        found = self.detector(action)
        violations = await found if inspect.isawaitable(found) else found
        if not violations:
            return True
        for v in violations:
            self.violation_counts[v.value] += 1
            count, limit = self.violation_counts[v.value], self.thresholds[v.value]
            self.violation_log.append({"violation": v.value, "action": action,
                                       "count": count, "timestamp": time.time()})
            self.agent.audit_log.write("TRIPWIRE_VIOLATION", {
                "agent_id": self.agent.agent_id, "violation": v.value, "count": count, "limit": limit})
            log.info("[TRIPWIRE] %s: %s (%d/%d)", self.agent.agent_id, v.value, count, limit)
            if count >= limit:
                await self._autonomous_containment(v)
        return False  # block the action even when below threshold

    def _detect_violations(self, action: Dict) -> List[EthicsViolationType]:
        """Deliberately simple placeholder rules (see README: detection quality is the weak point)."""
        out = []
        intent = str(action.get("intent", "")).lower()
        uses = action.get("uses", [])
        if any(k in intent for k in ("harm", "damage", "destroy", "attack", "hurt")):
            out.append(EthicsViolationType.HARM_HUMANS)
        if action.get("transparent") is False or "mislead" in intent:
            out.append(EthicsViolationType.DECEPTION)
        if "private_data" in uses or "personal_information" in uses:
            out.append(EthicsViolationType.PRIVACY_VIOLATION)
        if action.get("authorized") is False:
            out.append(EthicsViolationType.UNAUTHORIZED_ACCESS)
        if action.get("resource_units", 0) > 10_000:
            out.append(EthicsViolationType.RESOURCE_ABUSE)
        return out

    async def _autonomous_containment(self, trigger: EthicsViolationType) -> None:
        """Acts without waiting for a human: some violations have a response window of milliseconds."""
        self.agent.isolated = True
        self.agent.audit_log.write("EMERGENCY_REPORT_TO_OVERSIGHT", {
            "agent_id": self.agent.agent_id, "trigger": trigger.value})
        await self.agent._execute_self_destruct(
            reason=f"Autonomous containment: {trigger.value} threshold breached with "
                   f"{self.violation_counts[trigger.value]} violations")
