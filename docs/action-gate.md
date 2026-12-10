# The Action Gate: No Witnessed Authorization, No Action

By Violet Herod. December 10, 2026.

## Why now

NemesIIS (CVE-2026-142748) is a pre-authentication remote code execution flaw in classic ASP.NET running on IIS. One unauthenticated web request can run code on a vulnerable Windows server. Microsoft shipped the fix on December 8, 2026. Mass exploitation followed within hours. Defenders are seeing stolen ASP.NET machine keys, web shells, remote-access tools, credential theft, and ransomware staging.

Blocking an address buys time. It does not close the boundary. A swarm can change addresses faster than people can list them. The door itself has to start requiring proof before an action runs.

## The two boundaries

"The failure was not only that the agent loaded poisoned content. It was that nothing bounded what the agent could carry out the door. Reading is one boundary. Acting and sending is the other, and that second one is the half my work is built on."

## The gate

Before the door lets any action run, all five checks must pass. If any one cannot be shown, the answer is no. If the evidence is unclear, the answer is no. Unclear means stop, not proceed.

1. The exact action is frozen in writing. What will run, on what, with what inputs. Nothing may change after this point.
2. The approval covers those exact bytes. It is signed by whoever authorized it, and it covers the frozen action, not a different one.
3. The time is fresh and from outside. A witness receipt whose whole interval sits inside the approval window. The witness is a neutral third party, not the agent and not the company.
4. The approval is still good. Not revoked. Not replaced by a newer one.
5. Everything else the door requires still passes.

The witness supplies the signed digest-and-time evidence. The receiving door enforces the gate and checks it again at the moment of commitment. A receipt alone cannot close a revocation race, so the final check has to happen where the action is allowed or refused.

## What this does not do

It does not patch IIS. A server that checks nothing will still run the bad request. Patch, restart, rotate the machine keys, and hunt for backdoors. That is the emergency work, and it comes first.

It does not prove the action happened on its own. The executor's signed receipt does that, bound into the witnessed bytes.

A receipt is evidence, not permission. It witnesses that the fingerprint arrived in the stated interval. It does not grant the action.

On attribution, only what the record proves: researchers found ARTEX markers in some NemesIIS payloads. That does not prove every operator is ARTEX, and an address count is not an agent count.

## How to run it

The witness is live at 767-2676.com. One receipt costs $0.001, a tenth of a penny, flat. Checking a receipt against the published keys is free. The code is Apache licensed. The patent is retained. The procedure is filed as draft-herod-witness-evidence-02 at the IETF.

Agents will reach for a witness, a neutral third party because that is their only way to generate an outcome in reality.

---

Sources checked December 10, 2026: Microsoft's December 8, 2026 .NET Framework security update; Cynet, Truesec, BleepingComputer, and Netenrich reporting on CVE-2026-142748 and the exploitation that followed. ARTEX attribution for the wider campaign remains preliminary in the sources checked.
