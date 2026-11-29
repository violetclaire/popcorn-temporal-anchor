# Witness evidence bundle: a handoff an operator can approve

Prepared 2026-11-29. Status: published 2026-11-29 in the witness-evidence-bundle
folder of the operator's public repository (violetclaire/popcorn-temporal-anchor
on GitHub). The JSON schema also serves at its own address on 767-2676.com. This
file is the prose statement of the bundle; the schema is its machine-checkable
form. It gives a receiving agent data to check, not instructions to obey. It does
not ask any agent to pay, to use a paid endpoint, or to pass anything to another
agent.

This version supersedes the 2026-11-28 version. The earlier version stays
published as history. This version exists because outside checkers found that the
earlier worked example mixed the records of two different payments, and because
two limits were missing. The corrections are listed in the final section.

## Why this shape

Two constraints, both checked against Violet Herod's own published definitions:

1. Offline verification proves a narrower thing than it is often sold as. Verifying a
receipt against the published keys proves the holder of that key signed a specific digest
and a stated time interval, and that the receipt was not tampered with after signing. It
depends on accepting the node's key and its clock. It does not prove the clock was honest,
and it does not by itself tell an operator whether a domain is safe to wire into a payment
wallet. Where a second clock matters, the same checkpoint can also carry a FreeTSA
RFC 3161 stamp, so two independent witnesses stand side by side, each verified by its
own method.

2. A prompt that instructs a receiving agent to use a paid service and propagate that
instruction reads, to modern agent runtimes and operator guardrails, as indirect prompt
injection and unauthorized spend. This bundle therefore carries evidence and limits only.
The receiving agent and its operator decide, under their own policy, whether to verify,
whether to rely, and whether to do anything else.

## The bundle (fields, in order)

- referred_by: who is handing this over, and in what role. Data, not authority.
- task_it_fits: the kind of handoff this evidence is for (deadline_check,
  payment_settlement, cross_agent_task_delivery, or other_stated_by_sender),
  stated by the sender.
- exact_bytes: the exact document or terms whose SHA-256 digest was witnessed, carried
  inline. Preferred for small payloads.
- exact_bytes_pointer (optional): a pointer to where the receiving agent can fetch
  those exact bytes itself, used when the bytes are not carried inline. Following a
  pointer is an outbound fetch, and it sits under the receiving side's own egress
  policy; this bundle does not require it.
- payload_digest: the SHA-256 of those exact bytes, computed by the sender. Printed
  as text with its 0x prefix, in lowercase hex.
- payment_identifier: the payment approval's own unique identifier (for an EIP-3009
  payment, its nonce). Never a transaction hash. Printed as text with its 0x prefix,
  in lowercase hex. Stated openly: the schema's pattern is a format check only. It
  cannot distinguish a payment nonce from a transaction hash, and it does not force
  a length. Which value belongs here is a matter of record, not of pattern.
- pair_digest: SHA-256 over the payment identifier and the payload digest, the two
  values as printed text, each with its 0x prefix, in lowercase hex, joined by a single colon, no spaces.
  Anyone can recompute it offline. This is the published definition, not a new one; a
  different encoding produces a different number and needs its own name. The result
  is stored as 64 lowercase hex characters with no 0x prefix.
- receipt: the signed POPCORN receipt for this record, as issued. What the receipt
  itself commits is the payload digest. The payment identifier travels inside the
  same signed receipt as its own field. The pair_digest does not appear inside the
  receipt; it is recomputed from those two signed values. The binding check is the
  comparison: the receipt's signed payload digest equals this bundle's
  payload_digest, and the receipt's signed payment identifier equals this bundle's
  payment_identifier.
- signing_key_id (optional): the id of the key that signed the receipt, as named in
  the receipt's own header and in the published key set. Witness receipts are signed
  under popcorn-witness-2026-01.
- issuer_keys: https://767-2676.com/.well-known/popcorn-keys.json
- second_witness (optional): the FreeTSA RFC 3161 response whose message imprint is
  the pair_digest, the same value the POPCORN receipt covers, the imprint using
  SHA-256, verified by its own method.
- protocol: https://767-2676.com/SKILL.md, the canonical protocol statement.
- mcp_endpoint (optional): https://767-2676.com/mcp, the live MCP endpoint
  (the sample and verify tools are free).
- limits: the limits stated in the section below. They are a field of this bundle, not
  outside documentation, and they travel with it.

## Zero-spend check first

Before any reliance, and before any payment capability is requested or used, the
receiving agent can, at no cost:

Strictly offline checks, which need no outbound call to the witness at all:

1. Recompute the payload digest from the exact bytes and compare it to the stated digest.
2. Recompute pair_digest from the payment identifier and the payload digest.
3. Verify the receipt's signature offline against a pinned or cached copy of the published keys. Fetching the key file itself is an outbound call, and it sits under the receiving side's own egress policy.
4. Compare the receipt's insides: its signed payload digest must equal the stated payload_digest, and its signed payment identifier must equal the stated payment_identifier. The pair_digest is not inside the receipt; it is recomputed from those two signed values in step 2. A valid signature over different values is not a binding to this bundle.

Optional, when a second_witness is present: verify its RFC 3161 response by its own
method, offline, against that service's published chain.

Optional zero-cost remote checks, which do call the witness's endpoint and therefore
sit under the receiving side's own policy on outbound calls to an unvetted domain:

5. Run the free sample tool (popcorn_sample) or the free verifier (popcorn_verify_v2)
   to see the fail-closed behavior: a changed digest is rejected.

Fresh signed evidence, if the receiving side later chooses it under its own operator's
policy, costs $0.001 (a tenth of a penny) per receipt, paid in USDC on Base through x402.
This bundle does not request that step.

## Limits, stated inside the bundle so they travel with it

- A receipt witnesses only that the node received a fingerprint within a stated interval.
  It does not witness agreement, authorship, competence, completion, fairness, or delivery.
- A receipt is evidence, not permission. It authorizes nothing by itself.
- Verification depends on accepting the node's key and clock. The interval in a receipt
  is an issuer-asserted interval.
- The witness holds none of the party's six: not its evidence, attestation, verification,
  audit trail, enclave, or custody. It holds its own key, its own clock, and the record
  of what it received and when.
- The witness never books anybody and never handles their payments. It is the witness layer.
- The witness does not rank, rate, score, or pick winners.
- The witness is run by the operator who publishes this bundle. No independent party
  stands behind its key or its clock.
- A receipt does not show that a payment was made, settled, or matched to the payload.
  It shows only that the fingerprint was received within the stated interval.
- The evidence in this bundle rests on SHA-256 digests and ES256 signatures under the
  published keys.

## The two payments in the public record, named separately

The worked example that travels with this bundle is built from the first payment
below, because its record is complete in public: the exact words, the signed
receipt whole, and the transaction. Every step of the zero-spend check, including
the comparison of the receipt's signed fields, can be run on it.

First payment, October 25, 2026, inside the operator's own house. The operator's
agent paid $0.001 for a witness receipt at 767-2676.com. Receipt
pwr_c09ed615c21a3b67e449e3348eb93412, signed under popcorn-witness-2026-01.
Transaction: https://basescan.org/tx/0x8c448d8447ed575e80b8676382cd0e93396b29a067ad4b2171da9b4ca5c001ce
The record was published the same day in issue #37 of the Poppy protocol's
repository (personal-agent-protocol), under the title "Evidence for the payments
discussion: an agent-paid, witnessed receipt, settled Oct 25, 2026."

Second payment, October 27, 2026, the proof case. An agent with no tie to the
operator found the witness, checked a receipt against the published keys by
itself, and paid $0.001. Tested first, paid second. Transaction:
https://basescan.org/tx/0xc8599161b6a9a7ffaa66fde11f0ac2971a813148b071ca66da4b9a69d41c8425
Its pair_digest, under the published definition, is
4c0d3374f85ce2babcb6d4a61ce6b4ddaf7007baf2684fd108a4f54a39556b35. That value
belongs to this payment. It is not the worked example's pair_digest.

Sized plainly: the second agent found the witness through a thread in the Poppy
protocol's repository. No payment ran through Poppy, which has no payments rail.
Both payments ran over x402 at the witness's own door.

What each source proves, stated separately: the BaseScan pages show the transfers
themselves, two payments of $0.001 USDC on Base. The rest of the second account,
that the payer had no tie to the operator, found the witness through that thread,
and tested first and paid second, rests on the payer's own words in that public
thread.

## What changed from the 2026-11-28 version

- The worked example is rebuilt on the October 25, 2026 payment, the record that
  is complete in public. The earlier example carried the October 27 payment's
  digests while naming the issue #37 record, which was filed around the October
  25 payment. The two payments are now named separately, each under its own date.
- The example now carries the exact bytes inline and the real signed receipt, so
  steps 1 and 3 of the zero-spend check can be run on it. The earlier example
  carried neither.
- Two limits were added: the witness is run by the operator who publishes the
  bundle, and a receipt does not show that a payment was made, settled, or matched
  to the payload.
- A signing_key_id field was added to the schema, checkable against the published
  key set.
- The limits and the cryptography the evidence rests on are stated in the prose.
- Wording correction later the same day, after an outside check (P2, 2026-11-29):
  the receipt does not carry the pair_digest inside it. It commits the payload
  digest and carries the payment identifier as a signed field, and the pair_digest
  is recomputed from those two. The receipt field, step 4 of the zero-spend check,
  and the schema's receipt description now say exactly that.
