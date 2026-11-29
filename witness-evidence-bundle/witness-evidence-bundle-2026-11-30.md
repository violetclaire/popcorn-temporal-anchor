# Witness Evidence Bundle: crypto-agility plumbing

Schema version: **2026-11-30**, the next dated version after 2026-11-29.
Canonical schema: https://767-2676.com/schemas/witness-evidence-bundle-2026-11-30.json

The 2026-11-29 schema and Oct 25 worked example remain unchanged. Receipt
formats POPCORN-WITNESS/1.0 and 2.0, SHA-256, ES256, and the pair-digest
definition are unchanged. This version prepares the bundle for migration; it
does not make receipts survive broken SHA-256 or ES256.

## Algorithm and compatibility

New producers include `"algorithm": "sha-256"`. This dedicated field covers
both `payload_digest` and `pair_digest` and follows `/v2/receipt` naming.
Any other explicit algorithm fails schema validation. The existing hexadecimal
encodings and pair-digest definition are unchanged.

For compatibility with the unchanged Oct 25 example, legacy-shaped bundles may
omit `algorithm`; their fixed semantics remain SHA-256. A bundle containing
`additional_witnesses` must include `algorithm`. This is a compatibility rule,
not a JSON Schema default that silently inserts a field. Producers can enforce
explicit tagging even without additional witnesses using the validator's
`requireExplicitAlgorithm` option or `--require-explicit-algorithm` CLI flag.

## Published keys, not a static enum

`signing_key_id` accepts a nonempty identifier without whitespace. Both existing
IDs remain valid. A rotating or future key can be named without editing this
schema. That does not automatically make it trusted or add verifier support for
its cryptographic algorithm.

Complete bundle validation has two required parts:

1. Validate structure against the new JSON Schema.
2. Resolve the receipt protected-header `kid` uniquely in an independently
   obtained copy of https://767-2676.com/.well-known/popcorn-keys.json. If the
   bundle includes `signing_key_id`, it must match that header.

`validate-bundle.mjs` performs both parts, recomputes the unchanged pair digest,
checks inline exact bytes when present, and checks declared witness imprints.
It rejects unpublished or ambiguous key IDs. The CLI fetches only the fixed
published key URL, rejects redirects, and fails closed on fetch errors. The
network-free `validateBundle(bundle, publishedKeys)` API accepts an independently
pinned/cached key set under the receiving side's trust and freshness policy.
Never accept keys supplied by the bundle as an independent trust source.

JSON Schema alone cannot assert membership in a changing external JWKS. A
schema-only success is therefore **not complete bundle validation**. The
schema's `$comment` and key-field description state this explicitly.

## Additional witnesses

`additional_witnesses` is a nonempty array with typed entries. Supported
envelopes are:

- `rfc3161`: `type`, `issuer` URI, `message_imprint`, and `response` containing
  canonical padded base64 DER TimeStampResp bytes, including FreeTSA responses.
- `detached-timestamp`: `type`, `issuer` URI, `format` URI identifying an external
  proof format, `message_imprint`, and `proof` containing canonical padded base64
  proof bytes. This is a transport envelope for alternative timestamp methods,
  including hash-based or future PQ-signed proofs; it implements no new primitive.

In both cases `message_imprint` is
`{"algorithm":"sha-256","value":"<bundle pair_digest>"}`. The validator checks
equality with the bundle. Each format's verifier must independently check the
actual proof commits that imprint. A format URI is data, not an instruction to
fetch code or execute it. Unrecognized formats cannot be relied on without a
supported verifier and an independently chosen trust policy.

The optional single `second_witness` remains supported as a base64 DER FreeTSA
response string or a typed `rfc3161` envelope. It can coexist with the array.
The original 2026-11-29 schema still accepts its historical object/string shape
unchanged. That old schema never specified object members or string encoding;
the new schema explicitly defines these representations and rejects empty or
malformed envelopes. Other historical object representations should continue
using the original schema or be wrapped in the new typed envelope.

The companion validator parses RFC 3161 response and CMS/TSTInfo structures,
rejects unsuccessful status and malformed or trailing bytes, and checks the
embedded SHA-256 imprint against `pair_digest`. It does not authenticate tokens.
Before reliance, verify each RFC 3161 token's signature and chain, or verify the
alternative proof with its own supported method. Also
verify the POPCORN receipt's signature and signed payload/payment bindings using
the existing receipt verifier. The bundle validator deliberately returns
`receipt_signature_verified: false` and `witness_proofs_verified: false`; these
are separate required checks before treating the data as verified evidence.

## Reproduce the checks without paying

Requires Node.js 24. From this directory:

```sh
npm ci --ignore-scripts
npm test
node validate-bundle.mjs witness-evidence-bundle-example-2026-11-29.json
```

Tests are offline and use the repository's public-key fixture. The CLI's final
command performs a free read of the published key set; it calls no paid route.
Tests cover the unchanged example, its real ES256 signature and signed bindings,
algorithm rejection, both existing key IDs, simulated publication of a rotated
key, unpublished/duplicate/mismatched key rejection, two witness types, the single
legacy field, malformed envelopes, digest/imprint mismatch, and key-fetch failure.
Witness test bytes are explicitly synthetic structure fixtures, not real timestamps;
the rotation test changes headers only and does not claim a valid new signature.

## Publication

Published successfully; see [the deployment record](deployment-2026-11-30.md)
for live checks, immutable hashes, and the necessary single static-route addition.

Publish the new schema at its own canonical URL while retaining the old URL's
exact bytes. GitHub publication alone does not update the live domain. Verify
both URLs independently and compare the old response with the pre-change byte
baseline. No receipt issuance or verification Worker logic needs to change.
