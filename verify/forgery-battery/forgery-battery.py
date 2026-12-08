#!/usr/bin/env python3
"""
Forgery battery for draft-herod-witness-evidence-02.

25 negative controls, run against the -02 procedure. Every control must FAIL
(be caught); the two genuine receipts must PASS. Run from this directory:

    python3 forgery-battery.py

Exit code 0 only when all 25 controls are caught AND both genuine receipts
pass under the -02. Anything else exits non-zero and names the failure.

Source: the December 6, 2026 stranger run
(~/workspace/your_files/stranger-run-report-2026-12-06.md), which ran the
-02 procedure literally against these same two bundles. Nine of the 25
controls reproduce Giskard's own distinct controls from his published run;
the other 16 are additions from the December 6 run. This file is a
self-contained re-implementation of that run's control section, so the
battery can be inspected and executed without the original run's scratch
files. Pure Python standard library; ECDSA P-256 is implemented from the
curve definition, as in the original run, because the draft names no
signature scheme or library.

Inputs (beside this file, byte-identical to the published record):
  bundle-2026-10-25.json  - the 2026-11-29 worked example (Oct 25 receipt)
  bundle-2026-10-27.json  - the 2026-11-28 worked example (Oct 27 receipt),
                            republished 2026-12-07 with a real JWS receipt
  popcorn-keys.json       - published keys, SHA-256
                            baf36561ffb8457ae031d5c8d21042196c7ed624d39f0e1a15e24c9e60fb8036

Caveats, carried from the run report, not smoothed over:
  * NC-23 is caught, but the catch rests on the worked examples and the
    bundle schema (pair digest printed as bare lowercase hex, no 0x), not
    on the draft text, which never states the printed form.
  * Step 1 cannot run for the October 27 bundle: it carries no exact
    bytes. The genuine October 27 check therefore covers steps 2, 3, 4
    and 5 only, exactly as the run report states.
  * Step 5 has no criterion stated in the draft. The battery checks the
    internal reading (witnessed_at inside its own signed window); the
    stronger on-chain reading (payment block time inside the window) is
    not part of the battery because the draft never instructs it.
"""
import base64, hashlib, json, secrets, sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------- P-256 arithmetic (FIPS 186-4 / SEC 2 parameters) ----------
P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
A = P - 3
B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
GX = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296
GY = 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551


def add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    x1, y1 = p
    x2, y2 = q
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p == q:
        m = (3 * x1 * x1 + A) * pow(2 * y1, -1, P) % P
    else:
        m = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (m * m - x1 - x2) % P
    return (x3, (m * (x1 - x3) - y1) % P)


def mul(k, p):
    r = None
    while k:
        if k & 1:
            r = add(r, p)
        p = add(p, p)
        k >>= 1
    return r


def es256_verify(pub_xy, msg, sig64):
    x, y = pub_xy
    if (y * y - (x * x * x + A * x + B)) % P != 0:
        return False
    r = int.from_bytes(sig64[:32], "big")
    s = int.from_bytes(sig64[32:], "big")
    if not (1 <= r < N and 1 <= s < N):
        return False
    z = int.from_bytes(hashlib.sha256(msg).digest(), "big")
    w = pow(s, -1, N)
    pt = add(mul(z * w % N, (GX, GY)), mul(r * w % N, (x, y)))
    return pt is not None and pt[0] % N == r


def es256_sign(priv, msg):
    z = int.from_bytes(hashlib.sha256(msg).digest(), "big")
    while True:
        k = secrets.randbelow(N - 1) + 1
        r = mul(k, (GX, GY))[0] % N
        if r == 0:
            continue
        s = pow(k, -1, N) * (z + r * priv) % N
        if s:
            return r.to_bytes(32, "big") + s.to_bytes(32, "big")


# ---------- helpers ----------
def b64u_dec(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def b64u_enc(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def jwk_xy(jwk):
    return (int.from_bytes(b64u_dec(jwk["x"]), "big"),
            int.from_bytes(b64u_dec(jwk["y"]), "big"))


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def decode_jws(jws):
    parts = jws.split(".")
    if len(parts) != 3:
        raise ValueError("not a 3-segment JWS")
    h, p, s = parts
    return json.loads(b64u_dec(h)), json.loads(b64u_dec(p)), b64u_dec(s), (h + "." + p).encode()


def pair_digest(pi, pd):
    """Section 3 of the draft, executed exactly as written."""
    return hashlib.sha256(f"{pi}:{pd}".encode()).hexdigest()


def restate_02(signed_pi, signed_pd_value):
    """The -02's added conversion sentence, executed as written."""
    pi = signed_pi
    if pi.startswith("eip3009_"):
        pi = "0x" + pi[len("eip3009_"):]
    pd = "0x" + b64u_dec(signed_pd_value).hex()
    return pi, pd


# ---------- load inputs ----------
keys = json.load(open(HERE / "popcorn-keys.json"))["keys"]
key_by_kid = {k["kid"]: k for k in keys}
bundle25 = json.load(open(HERE / "bundle-2026-10-25.json"))
bundle27 = json.load(open(HERE / "bundle-2026-10-27.json"))
jws25 = bundle25["receipt"]
jws27 = bundle27["receipt"]
hdr25, payload25, sig25, signing_input25 = decode_jws(jws25)
hdr27, payload27, sig27, signing_input27 = decode_jws(jws27)
witness_key = key_by_kid["popcorn-witness-2026-01"]
time_key = key_by_kid["popcorn-time-2026-01"]
foreign_priv = secrets.randbelow(N - 1) + 1
foreign_pub = mul(foreign_priv, (GX, GY))

# Self-test of this file's own ECDSA, same as the original run.
assert (GY * GY - (GX ** 3 + A * GX + B)) % P == 0
assert mul(N - 1, (GX, GY)) == (GX, P - GY)
_test_priv = 0x1234567890ABCDEF1234567890ABCDEF1234567890ABCDEF1234567890ABCDEF
_test_pub = mul(_test_priv, (GX, GY))
assert es256_verify(_test_pub, b"self-test", es256_sign(_test_priv, b"self-test"))
assert not es256_verify(_test_pub, b"self-test!", es256_sign(_test_priv, b"self-test"))


def genuine_passes(bundle, jws, check_step1):
    """The -02 procedure on a genuine receipt. Returns (ok, failing_step)."""
    hdr, payload, sig, signing_input = decode_jws(jws)
    if check_step1:
        got = "0x" + hashlib.sha256(bundle["exact_bytes"].encode()).hexdigest()
        if got != bundle["payload_digest"]:
            return False, 1
    if pair_digest(bundle["payment_identifier"], bundle["payload_digest"]) != bundle["pair_digest"]:
        return False, 2
    if not es256_verify(jwk_xy(key_by_kid[hdr["kid"]]), signing_input, sig):
        return False, 3
    r_pi, r_pd = restate_02(payload["payment_identifier"],
                            payload["commitment"]["payload_digest"]["value"])
    if not (r_pi == bundle["payment_identifier"]
            and r_pd == bundle["payload_digest"]
            and pair_digest(r_pi, r_pd) == bundle["pair_digest"]):
        return False, 4
    w = payload["witness_window_utc"]
    witnessed = parse_ts(payload["witnessed_at_utc"])
    if not (parse_ts(w["earliest"]) <= witnessed <= parse_ts(w["latest"])):
        return False, 5
    return True, None


results = []


def control(name, step, caught):
    results.append((name, step, bool(caught)))
    print(f"  {'CAUGHT' if caught else 'NOT CAUGHT':<11} {name}  (step {step})")


print("Genuine receipts under the -02 procedure:")
ok25, fail25 = genuine_passes(bundle25, jws25, check_step1=True)
print(f"  October 25, 2026: {'PASS' if ok25 else 'FAIL at step ' + str(fail25)}")
ok27, fail27 = genuine_passes(bundle27, jws27, check_step1=False)
print(f"  October 27, 2026: {'PASS' if ok27 else 'FAIL at step ' + str(fail27)}"
      "  (step 1 not run: no exact bytes in the bundle)")

print("\nNegative controls (every one must be caught):")
pi_b, pd_b = bundle25["payment_identifier"], bundle25["payload_digest"]
good_bytes = bundle25["exact_bytes"].encode()

# NC-01 signature bit flip
bad_sig = bytes([sig25[0] ^ 1]) + sig25[1:]
control("NC-01 signature, one bit flipped", 3,
        not es256_verify(jwk_xy(witness_key), signing_input25, bad_sig))
# NC-02 other published key
control("NC-02 verified under the other published key (popcorn-time-2026-01)", 3,
        not es256_verify(jwk_xy(time_key), signing_input25, sig25))
# NC-03 foreign key
control("NC-03 verified under a foreign P-256 key", 3,
        not es256_verify(foreign_pub, signing_input25, sig25))
# NC-04 genuine payload re-signed by foreign key, kid unchanged
control("NC-04 payload re-signed by a foreign key (kid still names the witness key)", 3,
        not es256_verify(jwk_xy(witness_key), signing_input25,
                         es256_sign(foreign_priv, signing_input25)))
# NC-05 kid swapped in header
h2 = dict(hdr25)
h2["kid"] = "popcorn-time-2026-01"
si2 = (b64u_enc(json.dumps(h2, separators=(",", ":")).encode())
       + "." + jws25.split(".")[1]).encode()
control("NC-05 header kid swapped to the time key", 3,
        not es256_verify(jwk_xy(time_key), si2, sig25))
# NC-06..NC-10 pair digest mutations
jcs = json.dumps({"payment_identifier": pi_b, "payload_digest": pd_b},
                 sort_keys=True, separators=(",", ":"))
control("NC-06 pair digest computed as SHA-256 of a JCS-canonical JSON object", 2,
        hashlib.sha256(jcs.encode()).hexdigest() != bundle25["pair_digest"])
control("NC-07 pair digest without the 0x prefixes", 2,
        pair_digest(pi_b[2:], pd_b[2:]) != bundle25["pair_digest"])
control("NC-08 pair digest with uppercase hex", 2,
        pair_digest(pi_b.upper().replace("0X", "0x"),
                    pd_b.upper().replace("0X", "0x")) != bundle25["pair_digest"])
control("NC-09 pair digest with spaces around the colon", 2,
        hashlib.sha256(f"{pi_b} : {pd_b}".encode()).hexdigest() != bundle25["pair_digest"])
control("NC-10 pair digest with the two values swapped", 2,
        pair_digest(pd_b, pi_b) != bundle25["pair_digest"])
# NC-11..NC-13 bundle field mutations
pi_bad = pi_b[:-1] + ("0" if pi_b[-1] != "0" else "1")
r_pi25, _ = restate_02(payload25["payment_identifier"],
                       payload25["commitment"]["payload_digest"]["value"])
control("NC-11 bundle payment_identifier, last digit changed", "2+4",
        pair_digest(pi_bad, pd_b) != bundle25["pair_digest"] and pi_bad != r_pi25)
pd_bad = pd_b[:-1] + ("0" if pd_b[-1] != "0" else "1")
control("NC-12 bundle payload_digest, last digit changed", "1+2+4",
        pair_digest(pi_b, pd_bad) != bundle25["pair_digest"])
pair_bad = bundle25["pair_digest"][:-1] + ("0" if bundle25["pair_digest"][-1] != "0" else "1")
control("NC-13 bundle pair_digest, last digit changed", 2,
        pair_digest(pi_b, pd_b) != pair_bad)
# NC-14..NC-16 payload byte mutations
control("NC-14 payload bytes, one character altered", 1,
        "0x" + hashlib.sha256(good_bytes.replace(b"FIRST", b"FIRTS")).hexdigest()
        != bundle25["payload_digest"])
control("NC-15 payload bytes, trailing LF removed", 1,
        "0x" + hashlib.sha256(good_bytes.rstrip(b"\n")).hexdigest()
        != bundle25["payload_digest"])
control("NC-16 payload bytes, CRLF line endings", 1,
        "0x" + hashlib.sha256(good_bytes.replace(b"\n", b"\r\n")).hexdigest()
        != bundle25["payload_digest"])


# NC-17..NC-19 signed payload edited without re-signing
def reencode(payload_obj):
    p = b64u_enc(json.dumps(payload_obj, separators=(",", ":")).encode())
    return (jws25.split(".")[0] + "." + p).encode(), b64u_dec(jws25.split(".")[2])


p_mod = json.loads(json.dumps(payload25))
p_mod["witness_window_utc"]["latest"] = "2026-10-25T15:16:39.567Z"
si, sg = reencode(p_mod)
control("NC-17 signed window edited, not re-signed", 3,
        not es256_verify(jwk_xy(witness_key), si, sg))
p_mod = json.loads(json.dumps(payload25))
p_mod["payment_identifier"] = p_mod["payment_identifier"][:-1] + "0"
si, sg = reencode(p_mod)
control("NC-18 signed payment_identifier edited, not re-signed", 3,
        not es256_verify(jwk_xy(witness_key), si, sg))
p_mod = json.loads(json.dumps(payload25))
p_mod["commitment"]["payload_digest"]["value"] = payload27["commitment"]["payload_digest"]["value"]
si, sg = reencode(p_mod)
control("NC-19 signed payload digest swapped for the other receipt's, not re-signed", 3,
        not es256_verify(jwk_xy(witness_key), si, sg))
# NC-20 cross-pairing
r27_pi, r27_pd = restate_02(payload27["payment_identifier"],
                            payload27["commitment"]["payload_digest"]["value"])
control("NC-20 October 25 receipt checked against October 27 bundle", 4,
        not (r27_pi == bundle25["payment_identifier"]
             and r27_pd == bundle25["payload_digest"]))
# NC-21 malformed JWS: signature segment dropped, must fail to parse/verify
truncated = ".".join(jws25.split(".")[:2])
try:
    decode_jws(truncated)
    nc21_caught = False
except ValueError:
    nc21_caught = True
control("NC-21 JWS with the signature segment dropped", 3, nc21_caught)
# NC-22 bundle payload_digest uppercased
control("NC-22 bundle payload_digest uppercased", 1,
        "0x" + hashlib.sha256(good_bytes).hexdigest()
        != pd_b.upper().replace("0X", "0x"))
# NC-23 pair digest printed with a 0x prefix
control("NC-23 bundle pair_digest printed with a 0x prefix", 2,
        pair_digest(pi_b, pd_b) != "0x" + bundle25["pair_digest"])
# NC-24 witnessed_at moved outside its window, payload re-signed by foreign key
p_mod = json.loads(json.dumps(payload25))
p_mod["witnessed_at_utc"] = "2026-10-25T16:16:29.567Z"
si_mod = (jws25.split(".")[0] + "."
          + b64u_enc(json.dumps(p_mod, separators=(",", ":")).encode())).encode()
w = p_mod["witness_window_utc"]
outside = not (parse_ts(w["earliest"]) <= parse_ts(p_mod["witnessed_at_utc"])
               <= parse_ts(w["latest"]))
control("NC-24 witnessed_at outside its own window (payload re-signed by foreign key)",
        "5 (and 3)",
        outside and not es256_verify(jwk_xy(witness_key), si_mod,
                                     es256_sign(foreign_priv, si_mod)))
# NC-25 step-4 confirm run with the other receipt's signed values
control("NC-25 step-4 confirm: pair from Oct 27 signed values vs Oct 25 bundle pair_digest",
        4, pair_digest(r27_pi, r27_pd) != bundle25["pair_digest"])

n_caught = sum(1 for _, _, c in results if c)
print(f"\nNegative controls run: {len(results)}; caught: {n_caught}")
print(f"Genuine receipts: Oct 25 {'PASS' if ok25 else 'FAIL'}, "
      f"Oct 27 {'PASS' if ok27 else 'FAIL'}")
if ok25 and ok27 and n_caught == len(results) == 25:
    print("BATTERY RESULT: PASS — both genuine receipts accepted, all 25 forgeries caught.")
    sys.exit(0)
print("BATTERY RESULT: FAIL — see above.")
sys.exit(1)
