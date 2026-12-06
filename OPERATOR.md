# Publish the front page and existing service pages

## 1. Publish the front page

The source for `/` is now [site/operations-page/index.html](site/operations-page/index.html).
The live homepage is titled "True Witness Here | POPCORN & leTAIN Operations"
and is a long operations page, described in its own meta description as:
"The complete POPCORN and leTAIN operations page: tools, $0.001 USDC receipts,
verification, schedules, contracts, evidence, and service addresses in one
readable document." It is not the earlier NEED, YES, BOUNDARY, and TIME
sound-clock page.

Follow [site/operations-page/README.md](site/operations-page/README.md) to
publish the page. The old site/front-page sound-clock files and the
site/root-proof.patch files describe a previous homepage and
are superseded for the front page.

Retrieve the current deployed Worker before making the root-page change.
Preserve its other routes, service logic, signing keys, bindings, and configuration.
In particular, keep /v1/time, /v2/receipt, the compatible /v1/receipt path, /test-line, /schedule and its
examples, /agents, /.well-known/popcorn-keys.json, and the MCP installation
material at their current locations.

Updating GitHub or the private Sites preview does not update 767-2676.com.
Deploy the approved page through the existing Cloudflare Worker using a
valid Cloudflare sign-in, then verify the live domain.

## 2. Publish the demonstration

Publish the three files in [`site/demo`](site/demo) at these exact routes:

| Repository file | Public route |
| --- | --- |
| `site/demo/index.html` | `/demo` and `/demo/` |
| `site/demo/styles.css` | `/demo/styles.css` |
| `site/demo/demo.js` | `/demo/demo.js` |

Serve the HTML with UTF-8 and a restrictive same-origin policy that still
allows `connect-src https://raw.githubusercontent.com`. The page only fetches
the checked-in public STOP packet and `evaluation-outcomes.json`. It never
calls `/v1/time`, `/v2/receipt`, the compatible `/v1/receipt` path, a wallet, or an x402 client.

## 3. Publish the machine door

Publish [`skills/popcorn-temporal-anchor/SKILL.md`](skills/popcorn-temporal-anchor/SKILL.md)
verbatim at `https://767-2676.com/SKILL.md`. The identical OpenClaw package is
kept at [`openclaw/popcorn-temporal-anchor`](openclaw/popcorn-temporal-anchor).

## 4. Smoke-check without paying

From the repository root:

```bash
node --disable-warning=ExperimentalWarning --experimental-strip-types examples/witness/verify-settled-sample.mjs
```

Then check only the public pages and files:

- `/` is titled "True Witness Here | POPCORN & leTAIN Operations" and shows the long POPCORN and leTAIN operations page: tools, $0.001 USDC receipts, verification, schedules, contracts, evidence, and service addresses in one readable document.
- `/tone-spec.v1.json`, `/signal.md`, and the added `/llms.txt` mapping agree.
- `/demo` shows `Valid signature. Closed window. STOP.`
- `Flip byte 226` produces
  `witness_payload_digest_does_not_match_expected`.
- `/SKILL.md` begins with the settled-sample sequence.

Do not probe or submit either paid production endpoint as part of this deploy.
