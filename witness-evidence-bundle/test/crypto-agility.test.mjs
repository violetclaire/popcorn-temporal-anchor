import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createPublicKey, verify } from 'node:crypto';
import { validateBundle, validateBundleWithPublishedKeys, validateStructure, schema, KEYS_URL } from '../validate-bundle.mjs';
import { timestampFixture } from './rfc3161-fixture.mjs';

const example = JSON.parse(await readFile(new URL('../witness-evidence-bundle-example-2026-11-29.json', import.meta.url)));
const oldSchema = JSON.parse(await readFile(new URL('../witness-evidence-bundle-schema-2026-11-29.json', import.meta.url)));
const keys = JSON.parse(await readFile(new URL('../../packages/mcp/remote/fixtures/popcorn-keys.json', import.meta.url)));
const copy = value => structuredClone(value);
const fresh = () => ({ ...copy(example), algorithm: 'sha-256' });
// Synthetic structure-only test bytes, NOT timestamp evidence. Proof verification is separate.
const rfc = () => ({ type: 'rfc3161', issuer: 'https://freetsa.org', message_imprint: { algorithm: 'sha-256', value: example.pair_digest }, response: timestampFixture(example.pair_digest) });
const detached = () => ({ type: 'detached-timestamp', issuer: 'https://example.org', format: 'https://example.org/test-only-format', message_imprint: { algorithm: 'sha-256', value: example.pair_digest }, proof: 'AQID' });
function withKid(bundle, kid) {
  bundle.signing_key_id = kid;
  const parts = bundle.receipt.split('.');
  const header = JSON.parse(Buffer.from(parts[0], 'base64url'));
  parts[0] = Buffer.from(JSON.stringify({ ...header, kid })).toString('base64url');
  bundle.receipt = parts.join('.'); // Deliberately not a signature test.
  return bundle;
}

test('new schema has its own id and unchanged pair definition', () => {
  assert.equal(schema.$id, 'https://767-2676.com/schemas/witness-evidence-bundle-2026-11-30.json');
  assert.deepEqual(schema.properties.pair_digest, oldSchema.properties.pair_digest);
  assert.deepEqual(schema.properties.payload_digest, oldSchema.properties.payload_digest);
  assert.equal(schema.properties.signing_key_id.enum, undefined);
});
test('unchanged Oct 25 example validates with legacy algorithm semantics', () => {
  const result = validateBundle(example, keys);
  assert.equal(result.algorithm, 'sha-256');
  assert.equal(result.legacy_algorithm_omitted, true);
  assert.equal(result.receipt_signature_verified, false);
});
test('real Oct 25 receipt independently verifies with existing ES256 and signed bindings', () => {
  const [header, payload, signature] = example.receipt.split('.');
  const kid = JSON.parse(Buffer.from(header, 'base64url')).kid;
  const publicKey = createPublicKey({ key: keys.keys.find(key => key.kid === kid), format: 'jwk' });
  assert.equal(verify('sha256', Buffer.from(`${header}.${payload}`), { key: publicKey, dsaEncoding: 'ieee-p1363' }, Buffer.from(signature, 'base64url')), true);
  const claims = JSON.parse(Buffer.from(payload, 'base64url'));
  assert.equal(claims.commitment.payload_digest.algorithm, 'sha-256');
  assert.equal('0x' + Buffer.from(claims.commitment.payload_digest.value, 'base64url').toString('hex'), example.payload_digest);
  assert.equal(claims.payment_identifier.replace(/^eip3009_/, '0x'), example.payment_identifier);
});
test('explicit SHA-256 passes, all other algorithm values fail', () => {
  assert.equal(validateBundle(fresh(), keys, { requireExplicitAlgorithm: true }).schema_valid, true);
  for (const algorithm of ['sha-512', 'SHA-256', '', null, 256]) {
    assert.equal(validateStructure({ ...fresh(), algorithm }), false);
  }
  assert.throws(() => validateBundle(example, keys, { requireExplicitAlgorithm: true }), /new producers/);
});
test('both existing key IDs and a newly published key name resolve without schema changes', () => {
  for (const key of keys.keys) assert.equal(validateBundle(withKid(fresh(), key.kid), keys).published_key_resolved, true);
  const rotated = 'popcorn-witness-2027-rotation';
  const rotatedBundle = withKid(fresh(), rotated);
  assert.equal(validateStructure(rotatedBundle), true);
  assert.throws(() => validateBundle(rotatedBundle, keys), /resolve uniquely/);
  const updatedKeys = { keys: [...keys.keys, { ...keys.keys[0], kid: rotated }] };
  assert.equal(validateBundle(rotatedBundle, updatedKeys).published_key_resolved, true);
});
test('unpublished, missing, duplicate, and mismatched keys fail closed', () => {
  assert.throws(() => validateBundle(withKid(fresh(), 'not-published'), keys), /resolve uniquely/);
  assert.throws(() => validateBundle(fresh(), { keys: [] }), /unavailable or empty/);
  assert.throws(() => validateBundle(fresh(), { keys: [...keys.keys, ...keys.keys] }), /resolve uniquely/);
  assert.throws(() => validateBundle({ ...fresh(), signing_key_id: 'not-published' }, keys), /does not match/);
  const withoutHint = fresh(); delete withoutHint.signing_key_id;
  assert.equal(validateBundle(withoutHint, keys).signing_key_id, example.signing_key_id);
  assert.throws(() => validateBundle({ ...fresh(), receipt: {} }, keys), /compact JWS/);
});
test('two different witness types, legacy single witness, and coexistence validate structurally', () => {
  assert.equal(validateBundle({ ...fresh(), additional_witnesses: [rfc(), detached()] }, keys).witness_count, 2);
  assert.equal(validateBundle({ ...example, second_witness: rfc() }, keys).witness_count, 1);
  assert.equal(validateBundle({ ...example, second_witness: rfc().response }, keys).witness_count, 1);
  assert.equal(validateBundle({ ...fresh(), second_witness: rfc(), additional_witnesses: [detached()] }, keys).witness_count, 2);
  assert.equal(validateStructure({ ...example, additional_witnesses: [rfc(), detached()] }), false);
});
test('malformed witnesses, incorrect imprint, and noncanonical proof encoding fail', () => {
  for (const witness of [null, 42, {}, '', 'not base64!', { ...rfc(), response: '' }, { ...rfc(), type: 'unknown' }, { ...rfc(), extra: true }, { ...rfc(), message_imprint: {} }]) {
    assert.equal(validateStructure({ ...fresh(), second_witness: witness }), false);
  }
  for (const witnesses of [[], {}, [null], [detached(), {}]]) {
    assert.equal(validateStructure({ ...fresh(), additional_witnesses: witnesses }), false);
  }
  assert.throws(() => validateBundle({ ...fresh(), second_witness: { ...rfc(), message_imprint: { algorithm: 'sha-256', value: '0'.repeat(64) } } }, keys), /does not match pair_digest/);
  assert.throws(() => validateBundle({ ...fresh(), second_witness: 'AB==' }, keys), /noncanonical/);
});
test('digest binding remains exact and rejects modified payload or pair', () => {
  assert.throws(() => validateBundle({ ...fresh(), pair_digest: '0'.repeat(64) }, keys), /pair_digest/);
  assert.throws(() => validateBundle({ ...fresh(), exact_bytes: example.exact_bytes + ' ' }, keys), /exact_bytes/);
});
test('malformed token bytes, failure status, and incorrect embedded imprint fail', () => {
  for (const response of ['MAA=', 'AQID', timestampFixture(example.pair_digest, { status: 2 }), timestampFixture(example.pair_digest, { algorithm: '1.3.14.3.2.26' }), timestampFixture('0'.repeat(64)), Buffer.concat([Buffer.from(rfc().response, 'base64'), Buffer.from([0])]).toString('base64')]) {
    assert.throws(() => validateBundle({ ...fresh(), second_witness: response }, keys), /invalid RFC 3161/);
    assert.throws(() => validateBundle({ ...fresh(), additional_witnesses: [{ ...rfc(), response }] }, keys), /invalid RFC 3161/);
  }
});
test('online validation uses only fixed published endpoint and propagates fetch failure', async () => {
  const fetchImpl = async (url, options) => {
    assert.equal(url, KEYS_URL); assert.equal(options.redirect, 'error');
    return { ok: true, json: async () => keys };
  };
  assert.equal((await validateBundleWithPublishedKeys(fresh(), { fetchImpl })).published_key_resolved, true);
  await assert.rejects(validateBundleWithPublishedKeys(fresh(), { fetchImpl: async () => ({ ok: false, status: 503 }) }), /503/);
  await assert.rejects(validateBundleWithPublishedKeys(fresh(), { fetchImpl: async () => { throw new Error('offline'); } }), /offline/);
  await assert.rejects(validateBundleWithPublishedKeys(withKid(fresh(), 'unpublished'), { fetchImpl }), /resolve uniquely/);
  await assert.rejects(validateBundleWithPublishedKeys({ ...fresh(), issuer_keys: 'https://attacker.invalid/keys' }, { fetchImpl }), /schema validation/);
});
