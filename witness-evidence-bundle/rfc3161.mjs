import { fromBER } from 'asn1js';
import { TimeStampResp, SignedData, TSTInfo } from 'pkijs';

function parseAll(bytes) {
  const parsed = fromBER(bytes);
  if (parsed.offset !== bytes.byteLength || parsed.offset === -1) {
    throw new Error('malformed RFC 3161 ASN.1 encoding or trailing bytes');
  }
  return parsed.result;
}

/** Parse existing RFC 3161 structures and their imprint; do not verify signatures. */
export function checkRfc3161Response(base64, pairDigest) {
  try {
    const response = new TimeStampResp({ schema: parseAll(Buffer.from(base64, 'base64')) });
    if (![0, 1].includes(response.status.status) || !response.timeStampToken) {
      throw new Error('timestamp response is not granted or has no token');
    }
    if (response.timeStampToken.contentType !== '1.2.840.113549.1.7.2') {
      throw new Error('timestamp token is not CMS SignedData');
    }
    const signed = new SignedData({ schema: response.timeStampToken.content });
    if (signed.signerInfos.length !== 1 || signed.signerInfos[0].signature.getValue().byteLength === 0) {
      throw new Error('timestamp token must contain one signer and a nonempty signature');
    }
    if (signed.encapContentInfo.eContentType !== '1.2.840.113549.1.9.16.1.4' || !signed.encapContentInfo.eContent) {
      throw new Error('timestamp token has no encapsulated TSTInfo');
    }
    const info = new TSTInfo({ schema: parseAll(signed.encapContentInfo.eContent.getValue()) });
    if (info.version !== 1 || info.messageImprint.hashAlgorithm.algorithmId !== '2.16.840.1.101.3.4.2.1') {
      throw new Error('timestamp imprint must use SHA-256 in TSTInfo v1');
    }
    if (Buffer.from(info.messageImprint.hashedMessage.getValue()).toString('hex') !== pairDigest) {
      throw new Error('embedded timestamp imprint does not match pair_digest');
    }
  } catch (error) {
    throw new Error(`invalid RFC 3161 response: ${error.message}`, { cause: error });
  }
}
