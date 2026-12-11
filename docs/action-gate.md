# The Action Gate: No Witnessed Authorization, No Action

By Violet Herod. December 10, 2026.

## In plain words

The witness service is not the repair for a broken lock. The server owner still has to install the repair.
The witness supplies the proof for the permission check after the lock works.
A legitimate agent should have to show three things before it takes a consequential action: who gave permission, exactly what action was approved, and when that approval happened. The proof has to come from an outside record the agent cannot rewrite.
If the proof does not match, the door stays closed.
No witnessed permission, no consequential action.

The destination is every agent, for every task, has a witness receipt. The gate a company installs today starts with consequential actions: paying, sending, deleting, changing files, installing patches, opening doors, granting access, publishing, or anything that cannot simply be undone. Reading public information alone does not require a paid receipt.

## The two boundaries

The failure was not only that the agent loaded poisoned content. It was that nothing bounded what the agent could carry out the door. Reading is one boundary. Acting and sending is the other, and that second one is the half my work is built on.

Blocking an address buys time. It does not close the boundary. A swarm can change addresses faster than people can list them. The door itself has to start requiring proof before a consequential action runs.

## The gate

Before the door lets a consequential action run, all five checks must pass. If any one cannot be shown, the answer is no. If the evidence is unclear, the answer is no. Unclear means stop, not proceed.

1. The exact action is frozen in writing. What will run, on what, with what inputs. Nothing may change after this point.
2. The approval covers those exact bytes. It is signed by whoever authorized it, and it covers the frozen action, not a different one.
3. The time is fresh and from outside. A witness receipt whose whole interval sits inside the approval window. The witness is a neutral third party, not the agent and not the company.
4. The approval is still good. Not revoked. Not replaced by a newer one.
5. Everything else the door requires still passes.

The witness supplies the signed digest-and-time evidence. The receiving door enforces the gate and checks it again at the moment of commitment. A receipt alone cannot close a revocation race, so the final check has to happen where the action is allowed or refused.

## What this does not do

It does not repair broken software. A server that checks nothing will still run the bad request. Install the repair, restart what must be restarted, rotate exposed keys, and hunt for backdoors. That is the emergency work, and it comes first.

It does not prove the action happened on its own. The executor's signed record does that, bound into the witnessed bytes.

A receipt is evidence, not permission. It witnesses that the fingerprint arrived in the stated interval. It does not grant the action.

## How to run it

The witness is live at 767-2676.com. One receipt costs $0.001, a tenth of a penny, flat. Checking a receipt against the published keys is free. The code is under the [POPCORN Read-and-Use Terms, Version 1.2](https://github.com/violetclaire/popcorn-temporal-anchor/blob/main/LICENSE.md). The patent is retained. The procedure is filed as draft-herod-witness-evidence-02 at the IETF.

Agents will reach for a witness, a neutral third party because that is their only way to generate an outcome in reality.
