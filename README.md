# 🍄 MYCOJECT — Mycological Containment & Injection Technology

> **Agentdote: the antidote for rogue AI agents.**  
> MYCOJECT is an educational Python reference implementation exploring layered containment controls for multi-agent software: signed oversight commands, pre-action tripwires, bounded peer-warning propagation, a resource gateway abstraction, and a hash-linked audit log.

[![CI](https://github.com/jadhavS04/mycoject/actions/workflows/ci.yml/badge.svg)](https://github.com/jadhavS04/mycoject/actions)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)

**Important:** This is a learning/reference project, not a certified safety system or production enforcement product. Its controls run primarily as Python objects in one process. Read [Limitations and security boundaries](#limitations-and-security-boundaries) before relying on it.

## 📖 Read the article

**Agentdote: The Antidote for Rogue AI Agents**

Learn about the concept, biological inspiration, and architecture behind MYCOJECT.

[Read the full article on Medium →](https://medium.com/@shubhamjadhav04/agentdote-the-antidote-for-rogue-ai-agents-096897e1a8f6)

## Project at a glance

MYCOJECT explores a defence-in-depth approach for software agents that perform actions, use tools, and communicate with peer agents. Instead of depending on one check, the reference implementation separates several responsibilities:

| Layer / component | Responsibility | Implementation |
|---|---|---|
| Layer 1 — Signed oversight command | Verify that a high-impact command was signed by the configured authority; check freshness, target and nonce | RSA-PSS/SHA-256 signatures |
| Layer 2 — Behavioural tripwire | Inspect an action before its optional handler runs; block flagged actions and apply configured thresholds | Pluggable detector; default rules are illustrative |
| Layer 3 — Peer-warning protocol | Authenticate and relay a warning through an in-memory agent graph | Oversight signature, payload ID de-duplication and hop bound |
| Layer 4 — Gateway abstraction | Check registration, blacklist status and per-agent request quota | In-memory Python component |
| Cross-cutting — Audit log | Detect changes to records and broken event ordering/links | SHA-256 hash-linked sequence |
| Monitoring UI | Present example fleet status and event information | Optional Streamlit UI over fictional static data |

### 30-second explanation

> MYCOJECT is a Python reference architecture for layered containment in multi-agent AI systems. It demonstrates signed oversight commands, pre-action policy checks, bounded authenticated peer warnings, gateway quota and blacklist checks, and hash-chained event logging. I also built an optional read-only Streamlit dashboard using fictional sample data. The project is intended to demonstrate architecture and testing concepts; it is not a production safety controller.

## How it works

### 1. Normal action path

1. A caller submits an action dictionary to an agent.
2. The agent checks whether it is active and not isolated.
3. The tripwire inspects the action before the optional action handler is called.
4. If the action requests a resource and a gateway is configured, the gateway checks agent registration, blacklist status and quota.
5. If checks pass, the agent records the action and invokes the optional handler.
6. Relevant events are appended to the audit log.

A detected violation blocks the current action. When a configured violation threshold is reached, the prototype's containment path is invoked.

### 2. Signed oversight command

1. The Oversight component holds an RSA private key and signs a command payload.
2. Agents receive the corresponding public key and use it to verify the signature.
3. The agent checks command type, target, timestamp freshness and whether the nonce has already been accepted.
4. A valid command addressed to that agent can trigger the prototype's termination/containment flow.

The signature provides authenticity and integrity verification; it does **not** encrypt or conceal the command. The prototype's approval check counts distinct supplied approver labels. It does not authenticate real people or implement a production multi-party approval service.

### 3. Bounded peer warning

A reporting agent can ask Oversight to countersign a warning payload. Receiving agents verify the signature, reject duplicate payload IDs, respect the configured hop limit and relay the warning through the in-memory peer graph. This is a bounded software-message demonstration, not an uncontrolled propagation mechanism or a real network transport.

### 4. Audit trail

Audit entries include sequence information and a reference to the previous entry's hash. The verifier checks the event digest, sequence and previous-hash link. This makes many edits, deletions and reorderings detectable. The current in-memory chain is **tamper-evident, not immutable storage**.

## Architecture

```text
                       OVERSIGHT
                 RSA private signing key
                   /              \
          signed command      countersigned warning
                 |                    |
                 v                    v
        +----------------+     +--------------------+
        |     AGENT      |<--->| In-memory peer     |
        | public-key     |     | warning graph      |
        | verification   |     | hop limit + IDs    |
        +-------+--------+     +--------------------+
                |
                v
        +----------------+
        | Action pipeline|
        +-------+--------+
                |
                v
        +----------------+      +------------------+
        |   TRIPWIRE     |----->|   GATEWAY        |
        | pre-action     |      | registration     |
        | policy scan    |      | blacklist/quota  |
        +-------+--------+      +--------+---------+
                |                        |
                +-----------+------------+
                            |
                            v
                    Optional handler

       Runtime events from components
                    |
                    v
           +--------------------+
           | Hash-linked audit |
           | sequence           |
           +--------------------+

   Separate optional Streamlit dashboard
   -> fictional static sample data only
   -> no live runtime connection or control path
```

The dashboard is intentionally separate from the runtime. It does not query agent objects, the network, a database or devices.

## Repository structure

```text
mycoject/
├── .github/workflows/ci.yml
├── dashboard/
│   ├── __init__.py
│   ├── app.py
│   └── demo_data.py
├── docs/
│   ├── ARCHITECTURE.md
│   └── LOCAL_DEVELOPMENT.md
├── examples/
│   └── uav_fleet_demo.py
├── mycoject/
│   ├── __init__.py
│   ├── _crypto.py
│   ├── agent.py
│   ├── audit.py
│   ├── contagion.py
│   ├── gateway.py
│   ├── network.py
│   ├── oversight.py
│   └── tripwire.py
├── tests/
│   ├── test_dashboard_data.py
│   └── test_mycoject.py
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── SECURITY.md
└── pyproject.toml
```

## Technology stack

| Technology | Use |
|---|---|
| Python | Core implementation and asynchronous orchestration |
| `cryptography` | RSA key generation and RSA-PSS/SHA-256 signatures |
| Streamlit (optional) | Read-only sample-data dashboard |
| pytest / pytest-cov | Unit tests and coverage reporting |
| setuptools / `pyproject.toml` | Packaging and optional dependency groups |
| GitHub Actions | Automated test workflow across configured Python versions |

The core package requires `cryptography>=42`. The `dev` extra installs test tools. The `dashboard` extra installs Streamlit.

## Quick start

### Windows PowerShell

Run these commands from the repository root — the folder containing `pyproject.toml`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

# Run the example
python examples/uav_fleet_demo.py

# Run tests
python -m pytest

# Run tests with coverage
python -m pytest --cov=mycoject --cov-report=term-missing
```

### Run the optional dashboard

```powershell
python -m pip install -e ".[dev,dashboard]"
python -m streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit. The dashboard uses fictional static records only. It shows summary metrics, agent cards, event-severity indicators, filterable expandable audit-event examples, and a sample snapshot-integrity field. It does not issue commands or control agents.

### Dashboard compatibility note

The dashboard UI uses Streamlit-native metrics, containers, columns, progress bars, multiselect and expanders. It avoids pandas-backed `st.dataframe()` and `st.bar_chart()` rendering calls. This was changed after a Windows Application Control policy blocked a pandas vectorized DLL import during local rendering. This is a local compatibility workaround; it does not change the core containment logic.

## Run the example

```powershell
python examples/uav_fleet_demo.py
```

The example constructs a small in-memory agent network with illustrative UAV-style agent IDs, runs sample actions and containment/warning scenarios, and reports final states and audit integrity. These are software simulations: the example does not connect to or control physical UAVs or other equipment.

## Testing

The test suite covers important positive and negative cases, including:

- Signed command verification, altered payloads, wrong targets, stale commands and nonce replay.
- Distinct approver-label counting.
- Tripwire clean actions, flagged actions and threshold behaviour.
- Peer-warning signature validation, target integrity, hop limits and duplicate/loop handling.
- Gateway registration, quota and blacklist behaviour.
- Audit sequence/hash-link verification and tampering detection.
- Dashboard sample-data shape and simulation/read-only expectations.

A local development run reported **20 tests passing and 97% coverage**. This is a result from that specific local run, not a guarantee for every environment or commit. Re-run the suite on the commit you intend to present and check the GitHub Actions status for the current branch.

## Security properties demonstrated — and caveats

| Demonstrated property | Mechanism | Important caveat |
|---|---|---|
| Command authenticity and integrity | RSA-PSS/SHA-256 signature verification | Key provisioning and lifecycle are not production-grade |
| Basic freshness | Timestamp age check | Clock synchronisation and clock-skew policy need hardening |
| Basic replay resistance | Per-agent in-memory nonce tracking | State is not persistent or distributed |
| Bounded warning relay | Maximum hop count | In-memory graph only |
| Duplicate suppression | Payload ID tracking | In-memory state only |
| Resource decision point | Registration, blacklist and quota checks | Not an external enforcement gateway |
| Audit tamper evidence | Hash-linked event sequence | No durable append-only store or external trusted checkpoint |

## Limitations and security boundaries

MYCOJECT is an **educational reference implementation**, not a certified safety product. Do not rely on it as the sole protection for real AI agents, physical systems, UAVs, industrial equipment or sensitive services.

- **In-process enforcement:** The agent, tripwire, network and gateway are Python objects in one process. A compromised process may patch or bypass its own checks. Strong enforcement needs an independently managed supervisor or external policy-enforcement boundary.
- **Rule-based detection:** The default detector is illustrative and can produce false positives and false negatives. It is not a trained AI model or a reliable general-purpose classifier.
- **Gateway scope:** The gateway is an in-memory abstraction, not a hardened proxy, firewall, cloud IAM service or real resource-control plane.
- **Audit storage:** The hash chain detects many partial modifications, but the in-memory ledger can be rewritten if an attacker can replace the full ledger and its trusted checkpoint. It is not equivalent to immutable/WORM storage.
- **Key and identity management:** There is no production HSM integration, key rotation/revocation service, certificate authority or authenticated human approval workflow.
- **Approval semantics:** The current prototype counts distinct supplied approver labels; it does not prove the identity of the people represented by those labels.
- **Distributed operation:** The peer network is in-memory. There is no message broker, durable delivery, multi-host coordination or distributed consensus.
- **Dashboard:** The Streamlit interface uses fictional sample data and is not connected to runtime state.

## Developer documentation

- [Architecture and trust boundaries](docs/ARCHITECTURE.md)
- [Local development with VS Code on Windows](docs/LOCAL_DEVELOPMENT.md)
- [Security policy and limitations](SECURITY.md)
- [Contributing guide](CONTRIBUTING.md)

## Roadmap

- [ ] External supervisor / independently enforced containment boundary
- [ ] Production identity, protected key storage, key rotation and revocation
- [ ] Authenticated human approval workflow
- [ ] Durable audit storage with independently trusted checkpoints
- [ ] Validated policy engine and measured detector performance
- [ ] External gateway / policy enforcement point
- [ ] Distributed transport, delivery guarantees and persistence
- [ ] Authenticated read-only telemetry API for the dashboard
- [ ] Further integrations such as LangGraph, FastAPI and SQLAlchemy

## License

Released under the **Apache License 2.0**. See [LICENSE](LICENSE) for the complete terms.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please include tests for behavioural changes and avoid making claims of production safety without independent evidence.

**Author:** [Shubham Jadhav](https://github.com/jadhavS04) · [LinkedIn](https://linkedin.com/in/shubham-jadhav-501a78286)
