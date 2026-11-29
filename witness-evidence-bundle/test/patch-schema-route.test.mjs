import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
import {patchSchemaRoute} from '../patch-schema-route.mjs';
const schema=await readFile(new URL('../witness-evidence-bundle-schema-2026-11-30.json',import.meta.url),'utf8');
const anchor='  if (url.pathname === "/schemas/witness-evidence-bundle-2026-11-29.json") {';
test('static route insertion preserves surrounding source and serves exact GET/HEAD bytes',async()=>{
  for(const newline of ['\n','\r\n']) {
    const before=['// Preserve checkpoint marker','function handler(request) {','  const url = new URL(request.url);','  if (!["GET", "HEAD"].includes(request.method)) return null;','  const head = request.method === "HEAD";',anchor,'    return new Response("old schema bytes");','  }','  return null;','}'].join(newline);
    const patched=patchSchemaRoute(before,schema);
    assert.equal(patched.source.replace(patched.insertion,''),before);
    const ctx=vm.createContext({URL,Response});
    vm.runInContext(patched.source,ctx);
    const url='https://767-2676.com/schemas/witness-evidence-bundle-2026-11-30.json';
    assert.equal(await ctx.handler(new Request(url)).text(),schema);
    assert.equal(await ctx.handler(new Request(url,{method:'HEAD'})).text(),'');
    assert.equal(ctx.handler(new Request(url,{method:'POST'})),null);
    assert.equal(await ctx.handler(new Request(url.replace('11-30','11-29'))).text(),'old schema bytes');
    assert.throws(()=>patchSchemaRoute(patched.source,schema),/already exists/);
  }
});
test('static route patch refuses wrong schema or ambiguous/missing insertion point',()=>{
  assert.throws(()=>patchSchemaRoute(anchor,'{}'),/Unexpected schema/);
  assert.throws(()=>patchSchemaRoute('',schema),/exactly one/);
  assert.throws(()=>patchSchemaRoute(anchor+anchor,schema),/exactly one/);
});
