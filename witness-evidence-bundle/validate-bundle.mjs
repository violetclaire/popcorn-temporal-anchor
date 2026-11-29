import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import { checkRfc3161Response } from './rfc3161.mjs';

export const KEYS_URL = 'https://767-2676.com/.well-known/popcorn-keys.json';
export const schema = JSON.parse(await readFile(new URL('./witness-evidence-bundle-schema-2026-11-30.json', import.meta.url), 'utf8'));
const ajv = new Ajv2020({ allErrors: true, strict: true, allowUnionTypes: true });
addFormats(ajv);
export const validateStructure = ajv.compile(schema);

function requireCondition(condition, message) {
  if (!condition) throw new Error(message);
}

function receiptHeader(receipt) {
  const compact = typeof receipt === 'string' ? receipt
    : receipt?.witness_attestation?.compact_jws ?? receipt?.temporal_attestation?.compact_jws;
  requireCondition(typeof compact === 'string', 'receipt must contain a compact JWS to resolve its signing key');
  const parts = compact.split('.');
  requireCondition(parts.length === 3 && parts.every(part => /^[A-Za-z0-9_-]+$/.test(part)), 'malformed compact receipt');
  const bytes = Buffer.from(parts[0], 'base64url');
  requireCondition(bytes.toString('base64url') === parts[0], 'noncanonical protected receipt header');
  const header = JSON.parse(bytes.toString('utf8'));
  requireCondition(typeof header?.kid === 'string' && header.kid.length > 0, 'receipt protected header must name a signing key');
  return header;
}

function checkProofEncoding(proof) {
  requireCondition(Buffer.from(proof, 'base64').toString('base64') === proof, 'noncanonical witness base64');
}

/** Validate structure and published-key membership, NOT signatures or witness proofs.
 * publishedKeys must be independently obtained from KEYS_URL, never from the bundle.
 * This network-free entry point supports a caller-pinned copy under its own trust policy.
 */
export function validateBundle(bundle, publishedKeys, { requireExplicitAlgorithm = false } = {}) {
  requireCondition(validateStructure(bundle), `bundle schema validation failed: ${ajv.errorsText(validateStructure.errors)}`);
  requireCondition(!requireExplicitAlgorithm || bundle.algorithm === 'sha-256', 'new producers must include algorithm=sha-256');
  requireCondition(Array.isArray(publishedKeys?.keys) && publishedKeys.keys.length > 0, 'published issuer key set is unavailable or empty');
  const header = receiptHeader(bundle.receipt);
  if (bundle.signing_key_id !== undefined) {
    requireCondition(bundle.signing_key_id === header.kid, 'signing_key_id does not match receipt protected kid');
  }
  const matches = publishedKeys.keys.filter(key => key?.kid === header.kid);
  requireCondition(matches.length === 1, 'receipt signing key must resolve uniquely in the published issuer key set');
  requireCondition(typeof matches[0].kty === 'string' && matches[0].kty.length > 0, 'published signing key is malformed');
  const pair = createHash('sha256').update(`${bundle.payment_identifier}:${bundle.payload_digest}`, 'utf8').digest('hex');
  requireCondition(pair === bundle.pair_digest, 'pair_digest does not match the printed payment_identifier:payload_digest');
  if (bundle.exact_bytes !== undefined) {
    const payload = '0x' + createHash('sha256').update(bundle.exact_bytes, 'utf8').digest('hex');
    requireCondition(payload === bundle.payload_digest, 'exact_bytes does not match payload_digest');
  }
  const witnesses = [...(bundle.additional_witnesses ?? [])];
  if (bundle.second_witness !== undefined) witnesses.push(bundle.second_witness);
  for (const witness of witnesses) {
    if (typeof witness === 'string') {
      checkProofEncoding(witness);
      checkRfc3161Response(witness, bundle.pair_digest);
    } else {
      requireCondition(witness.message_imprint.value === bundle.pair_digest, 'witness message_imprint does not match pair_digest');
      checkProofEncoding(witness.type === 'rfc3161' ? witness.response : witness.proof);
      if (witness.type === 'rfc3161') checkRfc3161Response(witness.response, bundle.pair_digest);
    }
  }
  return {
    schema_valid: true,
    published_key_resolved: true,
    signing_key_id: header.kid,
    algorithm: bundle.algorithm ?? 'sha-256',
    legacy_algorithm_omitted: bundle.algorithm === undefined,
    witness_count: witnesses.length,
    receipt_signature_verified: false,
    witness_proofs_verified: false,
  };
}

// The online entry point fails closed on key-fetch errors, HTTP redirects, or bad JSON.
// It never follows bundle-supplied links or chooses a key endpoint from bundle data.
export async function validateBundleWithPublishedKeys(bundle, { fetchImpl = fetch, ...options } = {}) {
  requireCondition(validateStructure(bundle), `bundle schema validation failed: ${ajv.errorsText(validateStructure.errors)}`);
  const response = await fetchImpl(KEYS_URL, { redirect: 'error', signal: AbortSignal.timeout(10000) });
  requireCondition(response.ok, `published issuer key set unavailable: HTTP ${response.status}`);
  return validateBundle(bundle, await response.json(), options);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const args = process.argv.slice(2);
    const file = args.find(arg => !arg.startsWith('--'));
    requireCondition(file && args.every(arg => arg === file || arg === '--require-explicit-algorithm'), 'Usage: node validate-bundle.mjs bundle.json [--require-explicit-algorithm]');
    const bundle = JSON.parse(await readFile(file, 'utf8'));
    console.log(JSON.stringify(await validateBundleWithPublishedKeys(bundle, { requireExplicitAlgorithm: args.includes('--require-explicit-algorithm') }), null, 2));
  } catch (error) {
    console.error(`INVALID: ${error.message}`);
    process.exitCode = 1;
  }
}
