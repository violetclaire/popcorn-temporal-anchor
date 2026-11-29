# 2026-11-30 schema publication record

Published and verified **2026-11-29 at 19:45:38 UTC**. The schema version is
2026-11-30, the next date after the immutable 2026-11-29 version.

- Schema implementation commit: `ab8e2cc049f34c432d1586a84fc3b6e5481be79d`.
- Live URL: https://767-2676.com/schemas/witness-evidence-bundle-2026-11-30.json
- Cloudflare deployment: `f18f9b0c-57d4-442d-842a-e588fcb73047`.
- Active Worker version: `5eadbb94-ec90-4275-b9c6-a3ed57fae751`, at 100%.
- Prior version / rollback reference: `2ab6e68f-7f28-4af0-9fd1-125cb58344da`.

## Why a static route change was necessary

The production Worker hard-codes dated schema URLs in
`handleAgentReadinessSurface`. The new URL returned 404 after the schema was
committed to GitHub. Publication therefore required the brief's exception for a
necessary Worker change: one GET/HEAD static response route, added immediately
before the existing 2026-11-29 route. Receipt issuance and verification behavior
were not changed.

`patch-schema-route.mjs` records the exact additive transformation. It consumes a
fresh production source snapshot and the committed schema bytes. The old
repository Worker export was not deployed over production.

All 39 active module files were captured and checked before deployment. The
38 supporting modules were preserved byte-for-byte. Removing the one insertion
from the updated `index.js` reproduces the original source exactly.
GET/HEAD and method-gating checks passed for the new route and both old dated
routes. JavaScript syntax checking and all 24 repository Worker tests passed.

Publication used Cloudflare's content-only update endpoint. Post-deployment
module hashes matched the prepared content exactly. All runtime settings,
bindings, compatibility settings, and observability settings were unchanged.
Cloudflare replaced the earlier version-message annotations with
`workers/triggered_by: upload`; the new deployment carries the automatic-upload
audit message. This metadata difference was checked separately from runtime
configuration. No secret values were retrieved or replaced.

## Live checks

| Resource | Result | SHA-256 |
| --- | --- | --- |
| New 2026-11-30 schema | GET/HEAD 200; exact committed bytes | `ab6c499ab2f7d62dcb92bb9b562ee66480e1c561523240c572806016724156f8` |
| Existing 2026-11-29 schema | GET 200; original bytes unchanged | `a398c147b843db2c11f05fee2afa80aed4f517dee03a8e1d4d3266e4d6e2804f` |
| Homepage | GET 200; unchanged | `bcc9ae2fd689c679b1c29e790eb0c24c87ec157147dde438b18125425dc90cf8` |
| `/SKILL.md` | GET 200; unchanged | `837115ccf7f70d9677e757b841bdb501c0e4f2064168cc8b88c5509d6512671e` |
| Published issuer keys | GET 200; unchanged | `baf36561ffb8457ae031d5c8d21042196c7ed624d39f0e1a15e24c9e60fb8036` |

The unchanged Oct 25 example validates with the live published key set. Its
independent ES256 signature and signed payload/payment bindings passed the
offline test suite. The deployed schema bytes equal the tested schema bytes.
Negative checks reject a different algorithm, an unpublished receipt key, and
malformed RFC 3161 response bytes. Mixed RFC 3161 / detached-timestamp entries
and the legacy single witness pass structural validation. These witness tests
use labeled synthetic fixtures, not authenticated timestamp evidence.

Separately, the real historical FreeTSA response at
`/evidence/freetsa-popcorn-2026-10-14/checkpoint.tsr` parses successfully and its
embedded SHA-256 imprint matches the published checkpoint bytes:
`03eecd1ed8866d816e183834fbf7f94543ecca18d0a1adc0f3b798252e6058a2`.
No paid endpoint was called during publication or live verification.

## Worker source hashes

- Before: `700706a5ffc968bb24e321e4df0e8fbe17a99d6cff6823843beb4ea9f7a2b64e`.
- After: `f03ceaf6d34027d71c82a9816c331117acb457c2062b0f33d79d3afc0fa98a02`.

The original schema and worked-example repository files were not edited.
Published-key membership is enforced by the companion validator; a bare JSON
Schema engine cannot query the changing external key set. Token parsing and
imprint checks do not replace signature, certificate-chain, or alternative
proof verification before reliance.
