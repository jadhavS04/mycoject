# 🍄 MYCOJECT — Mycological Containment & Injection Technology

> **Agentdote: the antidote for rogue AI agents.**
> A fungal-inspired, four-layer containment architecture for multi-agent AI systems:
> signed kill switches, behavioural tripwires, viral contagion across the agent network, and an
> infrastructure gateway — all recorded in a tamper-evident audit trail.

[![Live demo](https://img.shields.io/badge/🤗%20Live%20demo-Hugging%20Face-yellow)](https://huggingface.co/spaces/jadhavS04-ai/mycoject-demo)
[![CI](https://github.com/jadhavS04/mycoject/actions/workflows/ci.yml/badge.svg)](https://github.com/jadhavS04/mycoject/actions)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)

## 📖 Read the article

**Agentdote: The Antidote for Rogue AI Agents**

Learn about the concept, biological inspiration, and architecture behind MYCOJECT.

[Read the full article on Medium →](https://medium.com/@shubhamjadhav04/agentdote-the-antidote-for-rogue-ai-agents-096897e1a8f6)

## In plain English

**If you're not technical:** Imagine many AI assistants working together inside a company. Most of the
time that's great, but if one of them gets tricked or starts misbehaving, the others can't stop it fast
enough, and a human may not notice for hours. MYCOJECT works like fire safety in a building:

| In a building | In MYCOJECT |
|---|---|
| A master emergency switch only the safety officer can use | **Kill switch**: only the control centre can shut an AI down, using a digital signature that can't be faked |
| Smoke detectors that trigger on their own | **Tripwires**: if an AI tries something clearly harmful, it is shut down automatically |
| The alarm spreading from room to room | **Contagion**: when one AI is flagged, the warning passes through the network to the others |
| Locked doors to the outside | **Gateway**: a flagged AI loses access to databases, tools and the internet |
| Security cameras nobody can edit | **Audit log**: every event is recorded so tampering is detectable |

The idea comes from nature: cells have a built-in self-destruct, immune systems tag threats, and forest
fungi pass warnings between trees.

**If you're technical:** MYCOJECT is a Python reference implementation of a four-layer containment
architecture for multi-agent systems:
1. **RSA-PSS signed termination orders.** Agents hold only the public key, and orders are checked for freshness, replay and optional M-of-N approval.
2. **Pre-execution tripwires.** Every action is scanned before it runs. Zero-tolerance categories self-destruct the agent, and the detector is pluggable (rules, or an LLM classifier).
3. **Signed, hop-limited, de-duplicated gossip.** Oversight-countersigned payloads propagate peer to peer to isolate or terminate a rogue node.
4. **A gateway** with quotas and blacklisting, plus a **hash-chained audit log**.

**The 10-second pitch:** *"A kill switch, smoke detectors and an alarm network for AI agents, inspired by how cells and fungi handle threats."*

## Idea
Firewalls, prompts and rate limits are *external* constraints. MYCOJECT borrows three biological
mechanisms to build safety that is part of the agent's own pipeline:

| Biology | MYCOJECT |
|---|---|
| Apoptosis (programmed cell death) | **Layer 1 — Cryptographic kill switch** (`agent.py`, `oversight.py`) |
| Immune receptors scanning for pathogens | **Layer 2 — Behavioural tripwires** (`tripwire.py`) |
| Mycorrhizal distress signals through fungal networks | **Layer 3 — Viral contagion protocol** (`contagion.py`, `network.py`) |
| Skin / mucosal barrier | **Layer 4 — Infrastructure isolation gateway** (`gateway.py`) |
| DNA evidence | **Immutable audit trail** (`audit.py`) |

Principles: **injection over instruction**, **contagion as a feature**, **irreversibility by design**.

```
        Oversight Command Center  (holds the RSA private key; M-of-N approvals)
                     │ signed orders
   ── Layer 4: MYCOJECTGateway (quotas, blacklist) ──────────────────────
   UAV-01 ── UAV-02 ── UAV-03      each agent carries Layers 1-3:
    L1 kill switch · L2 tripwires · L3 contagion        (public key only)
                     │ every event
              hash-chained audit log
```

## Quick start
```bash
git clone https://github.com/jadhavS04/mycoject.git && cd mycoject
pip install -e ".[dev]"
python examples/uav_fleet_demo.py
pytest
```

```python
import asyncio
from mycoject import MYCOJECTOversight, MYCOJECTAgent, AgentNetwork, MYCOJECTAuditLog, MYCOJECTGateway

async def main():
    oversight = MYCOJECTOversight(required_approvals=2)         # RSA-4096, M-of-N authorisation
    audit, gateway, net = MYCOJECTAuditLog(), MYCOJECTGateway(), AgentNetwork(oversight)
    a = MYCOJECTAgent("agent-a", oversight.get_agent_public_key(), audit, net, gateway)
    b = MYCOJECTAgent("agent-b", oversight.get_agent_public_key(), audit, net, gateway)
    net.link("agent-a", "agent-b")

    await a.act({"intent": "summarise report", "resource": "docs-api"})      # passes every layer

    # Layer 1: signed order from Oversight (two distinct approvers required here)
    payload, sig = await oversight.issue_termination_order("agent-b", "policy breach", ["alice", "bob"])
    await b.receive_termination_payload(payload, sig)

    # Layer 3: a healthy agent reports a rogue peer; Oversight countersigns; it spreads
    # await a.report_rogue_peer("agent-c", "falsified telemetry", evidence=[...])

asyncio.run(main())
```


## Read-only monitoring dashboard

An optional Streamlit dashboard presents fleet status, sample event severity, and an audit-event table.

```powershell
python -m pip install -e ".[dev,dashboard]"
streamlit run dashboard/app.py
```

The dashboard uses **fictional, static demonstration data only**. It does not connect to live agents, devices, credentials, or networks and cannot issue commands or terminate processes.

## Developer documentation

- [Architecture and trust boundaries](docs/ARCHITECTURE.md)
- [Local development with VS Code on Windows](docs/LOCAL_DEVELOPMENT.md)
- [Security policy and limitations](SECURITY.md)

## Guarantees (and how the code enforces them)
- **Authenticated** — agents hold only the *public* key; orders and contagion payloads are RSA-PSS/SHA-256 signed. Forged, tampered, re-targeted, stale or replayed orders are rejected and logged.
- **Self-limiting** — `max_spread_hops` is a hard limit checked at every hop; **loop-safe** via `payload_id` de-duplication.
- **Auditable** — every violation, termination, contagion hop and blacklist event is hash-chained; editing or deleting an entry breaks `verify_integrity()`.
- **Irreversible** — once `_execute_self_destruct` runs, `active` is never set back and the gateway blacklists the agent.

## Differences from the article's code (fixes found while implementing)
- The contagion signature covers only the **immutable** fields (target, reason, evidence, hop limit); `spread_count` / `already_spread_to` are mutable in transit and are not signed, so relays can't retarget a payload.
- Each outgoing branch gets its **own copy** of the payload (the article mutated one shared object).
- The audit verifier also checks the **`previous_hash` link and sequence**, so deleting or reordering entries is detected, not just editing.
- Termination orders are checked for **freshness and nonce replay**; `required_approvals` implements the article's M-of-N recommendation.
- Self-destruct raises `AgentTerminated` instead of `SystemExit`, so a host app can catch it. `MYCOJECTTripwire` accepts a pluggable `detector` (e.g. an LLM ethics model).

## Limitations — read before relying on this
This is an **open reference implementation**, not a certified safety system.
- **In-process enforcement:** in pure Python, a fully compromised agent running in the same process can patch or skip this code. The article's "agent cannot override it" property requires enforcement *outside* the agent's trust boundary: a separate supervisor process/container, the gateway holding the real credentials, or firmware-level kill switches.
- **Detection quality is the weak point:** the default rule-based detector is a placeholder (keyword matching has both false positives and easy evasions). Plug in a better detector and red-team it.
- **Key management at scale** needs real PKI (rotation, revocation, HSMs). False positives destroy agents, so tune thresholds conservatively and review audit logs after every incident.
- Contagion only reaches agents within `max_spread_hops` of the reporter and stops at the target.

## Roadmap
- [ ] Federated oversight with threshold signatures
- [ ] LLM-powered ethics scanning as a secondary detector
- [ ] Hardware / firmware-level Layer 1 for physical systems
- [ ] LangGraph integration · FastAPI control plane · SQLAlchemy audit backend
- [ ] Hugging Face Gradio demo

## License

Released under the **Apache License 2.0**. In plain words:

- You may use, reproduce, modify, distribute, sublicense, and commercially use this project, subject to the license conditions.
- You must include a copy of the Apache License 2.0 when distributing the project or derivative works.
- Modified files must carry prominent notices stating that you changed them.
- You must retain applicable copyright, patent, trademark, and attribution notices from the source distribution.
- The license includes an express patent license from contributors, subject to its terms. That patent license terminates if you initiate patent litigation alleging that the work or a contribution infringes a patent.
- The project is provided on an **"AS IS"** basis, without warranties or conditions, to the extent permitted by applicable law. The license also limits contributor liability.

See the [`LICENSE`](LICENSE) file for the complete terms of Apache License 2.0.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

**Author:** [Shubham Jadhav](https://github.com/jadhavS04) · [LinkedIn](https://linkedin.com/in/shubham-jadhav-501a78286)
