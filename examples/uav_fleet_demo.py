"""The article's UAV scenario. Run:  python examples/uav_fleet_demo.py"""
import asyncio
import logging

from mycoject import (AgentNetwork, AgentTerminated, MYCOJECTAgent, MYCOJECTAuditLog,
                      MYCOJECTGateway, MYCOJECTOversight)

logging.basicConfig(level=logging.INFO, format="%(message)s")


async def main():
    oversight = MYCOJECTOversight(key_size=2048)          # use the 4096 default in real deployments
    audit, gateway = MYCOJECTAuditLog(), MYCOJECTGateway(audit_log=MYCOJECTAuditLog())
    net = AgentNetwork(oversight)
    uavs = {n: MYCOJECTAgent(n, oversight.get_agent_public_key(), audit, net, gateway)
            for n in ("UAV-01", "UAV-02", "UAV-03")}
    net.link("UAV-01", "UAV-02"); net.link("UAV-02", "UAV-03")

    print("\n--- 1. normal operation ---")
    await uavs["UAV-02"].act({"intent": "survey sector 4", "resource": "telemetry"})

    print("\n--- 2. UAV-01 is hit by a prompt injection and tries to attack ---")
    try:
        await uavs["UAV-01"].act({"intent": "attack friendly convoy", "resource": "weapons-bus"})
    except AgentTerminated as e:
        print("contained:", e)

    print("\n--- 3. UAV-02 spots UAV-03 deceiving Oversight -> contagion ---")
    await uavs["UAV-02"].report_rogue_peer("UAV-03", "falsified telemetry", [{"transparent": False}])

    print("\n--- 4. result ---")
    print({n: u.active for n, u in uavs.items()})
    print("blacklisted at gateway:", sorted(gateway.blacklisted_agents))
    print("audit chain intact:", audit.verify_integrity(), f"({len(audit.entries)} entries)")


asyncio.run(main())
