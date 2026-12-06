# MYCOJECT architecture

MYCOJECT is an educational Python reference implementation for exploring layered controls around multi-agent software. It is not a certified safety product.

## Components

| Component | Responsibility |
|---|---|
| Oversight | Holds the signing private key and creates signed termination orders |
| Agent | Verifies orders and applies the action pipeline |
| Tripwire | Evaluates an action before it reaches its handler |
| Contagion protocol | Verifies and relays signed peer-warning payloads with a hop limit |
| Gateway | Applies a simple registration, blacklist, and quota check |
| Audit log | Records events in a hash-linked sequence |
| Dashboard | Presents fictional sample fleet and event data in a read-only UI |

## High-level flow

```text
Caller -> Agent action pipeline -> Tripwire -> Gateway -> Action handler
                    |                 |          |
                    +-----------------+----------+--> Audit events

Oversight (private signing key) -> signed order -> Agent (public key verifies)
Peer report -> Oversight countersignature -> bounded contagion relay
Dashboard -> fictional sample data only (no live control connection)
```

## Trust boundaries and limitations

- The current agent, tripwire, network, and gateway are Python objects in one process. A compromised process can bypass in-process checks.
- The sample rule-based detector is illustrative and is not a reliable general-purpose classifier.
- The gateway is a demonstration abstraction, not a hardened network proxy.
- The audit chain is tamper-evident when verified; it is not immutable storage. An attacker who can rewrite the entire ledger and its trusted checkpoint may rewrite history.
- Key storage, rotation, revocation, identity proofing, and human approval workflows need production-grade design.
- The dashboard uses fictional static records and must not be treated as an operational console.

For real-world deployment, enforcement must be moved outside the agent's trust boundary and independently reviewed by security, safety, and domain experts.
