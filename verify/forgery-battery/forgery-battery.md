# The 25-case forgery battery for draft-herod-witness-evidence-02

Run date: December 6, 2026. Rebuilt as a runnable package December 8, 2026.
Result: both genuine receipts pass under the -02; all 25 forgeries are caught.

## How to run it

```
python3 forgery-battery.py
```

Exit code 0 only when both genuine receipts pass and all 25 controls are
caught. It needs nothing but the files in this folder and a Python 3
standard library. No network, no dependencies, no witness contact.

## What it proves

A checker following Section 7 of the -02, literally, accepts the October 25
and October 27, 2026 receipts and rejects every mutation below. Each control
is one way to forge or corrupt a bundle; each must fail, and each does.

## The 25 controls

| # | Mutation | Caught at |
|---|---|---|
| NC-01 | Signature, one bit flipped | Step 3 |
| NC-02 | Verified under the other published key (popcorn-time-2026-01) | Step 3 |
| NC-03 | Verified under a foreign P-256 key | Step 3 |
| NC-04 | Genuine payload re-signed by a foreign key, kid unchanged | Step 3 |
| NC-05 | Header kid swapped to the time key | Step 3 |
| NC-06 | Pair digest computed as SHA-256 of a JCS-canonical JSON object | Step 2 |
| NC-07 | Pair digest without the 0x prefixes | Step 2 |
| NC-08 | Pair digest with uppercase hex | Step 2 |
| NC-09 | Pair digest with spaces around the colon | Step 2 |
| NC-10 | Pair digest with the two values swapped | Step 2 |
| NC-11 | Bundle payment_identifier, last digit changed | Steps 2, 4 |
| NC-12 | Bundle payload_digest, last digit changed | Steps 1, 2, 4 |
| NC-13 | Bundle pair_digest, last digit changed | Step 2 |
| NC-14 | Payload bytes, one character altered | Step 1 |
| NC-15 | Payload bytes, trailing LF removed | Step 1 |
| NC-16 | Payload bytes, CRLF line endings | Step 1 |
| NC-17 | Signed window edited, not re-signed | Step 3 |
| NC-18 | Signed payment identifier edited, not re-signed | Step 3 |
| NC-19 | Signed payload digest swapped for the other receipt's, not re-signed | Step 3 |
| NC-20 | October 25 receipt checked against the October 27 bundle | Step 4 |
| NC-21 | JWS with the signature segment dropped | Step 3 |
| NC-22 | Bundle payload_digest uppercased | Step 1 |
| NC-23 | Bundle pair_digest printed with a 0x prefix | Step 2 |
| NC-24 | witnessed_at moved outside its own window, payload re-signed by a foreign key | Steps 5 and 3 |
| NC-25 | Step 4 confirm run with the other receipt's signed values | Step 4 |

## Where it came from

The December 6, 2026 stranger run
(`stranger-run-report-2026-12-06.md`) executed the -02 procedure literally
against the two published receipts. Giskard ran 17 controls in his own
published run; his nine distinct controls are all in this battery (NC-01,
02, 03, 06, 07, 08, 11, 14, 17) and each was independently reproduced. The
other 16 were added by the December 6 run.

## What is in this folder

- `forgery-battery.py` — the battery itself. A self-contained
  re-implementation of the December 6 run's control section, written so it
  runs from the files beside it with no scratch directory.
- `bundle-2026-10-25.json` — the 2026-11-29 worked example, byte-identical
  to the published file.
- `bundle-2026-10-27.json` — the 2026-11-28 worked example, byte-identical
  to the published file as republished December 7, 2026, with a real JWS
  receipt.
- `popcorn-keys.json` — the published keys, SHA-256
  baf36561ffb8457ae031d5c8d21042196c7ed624d39f0e1a15e24c9e60fb8036,
  the same hash recorded in the December 6 run report.

## Two differences from the original run, stated plainly

1. NC-21 in the original run checked the segment count loosely. Here it
   actually attempts to parse and verify the two-segment JWS, and confirms
   it fails. The verdict is the same; the check is stricter.
2. The original run fetched the October 27 JWS from a comment in Poppy
   issue #44, because the worked example then carried only a prose
   pointer. The example was republished December 7 with a real JWS, so
   this battery reads it from the bundle file itself, like the October 25
   one.

## Limits, not smoothed over

- NC-23 is caught, but the catch rests on the worked examples and the
  bundle schema (the pair digest printed as bare lowercase hex, no 0x),
  not on the draft text, which never states the printed form.
- Step 1 cannot run for the October 27 bundle: it carries no exact bytes.
  Its genuine check covers steps 2, 3, 4 and 5 only.
- Step 5 has no criterion stated in the draft. The battery checks the
  internal reading (witnessed_at inside its own signed window). The
  stronger on-chain reading (payment block time inside the window) is not
  part of the battery, because the draft never instructs it.

## Verification of this package

Ran three times, December 8, 2026: exit code 0 each time, identical output.
Both genuine receipts pass; 25 of 25 controls caught.
