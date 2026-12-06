import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.mjs';
test('production entry cannot enable commerce accidentally',async()=>{
 for(const path of ['/api/entitlement','/api/checkout','/api/payos/webhook']){
 const response=await worker.fetch(new Request('https://example.com'+path),{DB:{},COMMERCE_ENABLED:'true',PAYMENTS_ENABLED:'true'});
 assert.equal(response.status,503);
 }
});
test('static website remains available while commerce is locked',async()=>{
 const response=await worker.fetch(new Request('https://example.com/'),{ASSETS:{fetch:()=>new Response('ok')}});
 assert.equal(await response.text(),'ok');
});
