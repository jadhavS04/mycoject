# MYCOJECT architecture

MYCOJECT is an educational Python reference implementation for exploring layered controls around multi-agent software. It is not a certified safety product or an independently enforced production control plane.

## Components

| Component | Responsibility |
|---|---|
| Oversight | Holds the RSA signing private key; creates signed termination orders and countersigned peer-warning payloads |
| Agent | Holds the public key; verifies addressed commands and coordinates the pre-action pipeline |
| Tripwire | Evaluates an action before its optional handler is invoked; blocks flagged actions and tracks configured thresholds |
| Contagion protocol | Verifies and relays signed peer-warning payloads through an in-memory graph with hop limits and duplicate suppression |
| Gateway | Applies in-memory registration, blacklist and per-agent quota checks |
| Audit log | Records events in a hash-linked sequence and verifies sequence, previous-hash links and digests |
| Dashboard | Presents fictional sample fleet and event data in a read-only Streamlit UI; it is separate from runtime state |

## Conceptual architecture

```text
                       OVERSIGHT
                RSA private signing key
                  /               \
       signed termination     countersigned warning
              |                      |
              v                      v
      +---------------+       +------------------+
      |     AGENT     |<----->| In-memory peer   |
      | public-key    |       | warning graph    |
      | verification  |       | hop limit + IDs  |
      +-------+-------+       +------------------+
              |
              v
       Action pipeline
              |
              v
       +-------------+        +-----------------+
       |  TRIPWIRE   |------->|    GATEWAY      |
       | pre-action  |        | registration    |
       | policy scan |        | blacklist/quota |
       +------+------+        +--------+--------+
              |                        |
              +-----------+------------+
                          |
                          v
                  Optional handler

        Events from runtime components
                          |
                          v
                 +------------------+
                 | Hash-linked audit|
                 | sequence         |
                 +------------------+

     Separate optional Streamlit dashboard
     -> fictional static sample data only
     -> no live runtime connection/control path
```

## Normal action flow

1. A caller submits an action dictionary to an agent.
2. The agent checks its active and isolated state.
3. The tripwire inspects the action before the optional handler is invoked.
4. If a resource is requested and a gateway is configured, the gateway checks registration, blacklist status and quota.
5. If checks pass, the agent records the action and invokes the optional handler.
6. Relevant decisions and events are written to the audit log.

A detected violation blocks the current action. Reaching a configured threshold triggers the prototype containment path.

## Signed oversight command flow

1. Oversight constructs a command payload and signs it with its private key using RSA-PSS/SHA-256.
2. The agent verifies the signature using the configured public key.
3. The agent checks command type, target, timestamp freshness and nonce replay.
4. A valid command addressed to that agent can invoke the prototype termination/containment flow.

A digital signature provides authenticity and integrity verification; it does not encrypt the payload. The prototype approval check counts distinct supplied approver labels; it does not authenticate human identities.

## Peer-warning flow

A reporting agent asks Oversight to countersign a warning. Receiving agents verify the signed fields, suppress duplicate payload IDs and obey the configured maximum hop count while relaying through the in-memory graph. This is a bounded software-message demonstration, not a real distributed transport.

## Dashboard boundary

The dashboard in `dashboard/app.py` obtains deterministic fictional records from `dashboard/demo_data.py`. It displays summary metrics, agent cards, event-severity indicators and expandable event details. It does not query runtime agent objects, the network, a database, physical devices or credentials. Its sample integrity field is not a live verification of the runtime audit object.

## Trust boundaries and limitations

- The current agent, tripwire, network and gateway are Python objects in one process. A compromised process can bypass in-process checks.
- The default rule-based detector is illustrative and is not a reliable general-purpose classifier.
- The gateway is a demonstration abstraction, not a hardened network proxy or external policy-enforcement point.
- The audit chain is tamper-evident when verified; it is not immutable storage. An attacker who can rewrite the entire ledger and its trusted checkpoint may rewrite history.
- Key storage, rotation, revocation, identity proofing and human approval workflows need production-grade design.
- The peer graph and replay/duplicate tracking are in-memory and do not provide persistence or multi-host coordination.
- The dashboard uses fictional static records and must not be treated as an operational console.

For real-world deployment, enforcement must be moved outside the agent's trust boundary and independently reviewed by security, safety and domain experts.
