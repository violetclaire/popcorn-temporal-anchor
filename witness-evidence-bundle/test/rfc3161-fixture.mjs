import * as asn1 from 'asn1js';
import * as pki from 'pkijs';

// Synthetic ASN.1 structure only. The signature is deliberately not valid evidence.
export function timestampFixture(pairDigest, { status = 0, algorithm = '2.16.840.1.101.3.4.2.1' } = {}) {
  const hash = new pki.AlgorithmIdentifier({ algorithmId: algorithm });
  const info = new pki.TSTInfo({ version: 1, policy: '1.2.3.4',
    messageImprint: new pki.MessageImprint({ hashAlgorithm: hash, hashedMessage: new asn1.OctetString({ valueHex: Buffer.from(pairDigest, 'hex') }) }),
    serialNumber: new asn1.Integer({ value: 1 }), genTime: new Date('2026-11-29T00:00:00Z') });
  const signed = new pki.SignedData({ version: 3, digestAlgorithms: [hash],
    encapContentInfo: new pki.EncapsulatedContentInfo({ eContentType: '1.2.840.113549.1.9.16.1.4', eContent: new asn1.OctetString({ valueHex: info.toSchema().toBER(false) }) }),
    signerInfos: [new pki.SignerInfo({ version: 1, sid: new pki.IssuerAndSerialNumber({ serialNumber: new asn1.Integer({ value: 1 }) }),
      digestAlgorithm: hash, signatureAlgorithm: new pki.AlgorithmIdentifier({ algorithmId: '1.2.840.10045.4.3.2' }),
      signature: new asn1.OctetString({ valueHex: new Uint8Array([1, 2, 3]) }) })] });
  const response = new pki.TimeStampResp({ status: new pki.PKIStatusInfo({ status }),
    timeStampToken: new pki.ContentInfo({ contentType: '1.2.840.113549.1.7.2', content: signed.toSchema(true) }) });
  return Buffer.from(response.toSchema().toBER(false)).toString('base64');
}
