/** Add only the new static route to a freshly retrieved production index.js.
 * Never deploy the repository's historical Worker snapshot over live production.
 */
export function patchSchemaRoute(source, schemaBytes) {
  const path = '/schemas/witness-evidence-bundle-2026-11-30.json';
  if (JSON.parse(schemaBytes).$id !== 'https://767-2676.com' + path) throw new Error('Unexpected schema $id');
  if (source.includes(path)) throw new Error('New schema route already exists; inspect live state');
  const anchor = '  if (url.pathname === "/schemas/witness-evidence-bundle-2026-11-29.json") {';
  if (source.split(anchor).length !== 2) throw new Error('Expected exactly one historical schema route');
  const newline = source.includes('\r\n') ? '\r\n' : '\n';
  const insertion = [
    `  if (url.pathname === ${JSON.stringify(path)}) {`,
    `    const body = ${JSON.stringify(schemaBytes)};`,
    '    return new Response(head ? null : body, { status: 200, headers: { "access-control-allow-origin": "*", "cache-control": "public, max-age=300", "content-type": "application/json; charset=utf-8", "x-content-type-options": "nosniff" } });',
    '  }',
    '',
  ].join(newline);
  return { source: source.replace(anchor, insertion + anchor), insertion };
}
