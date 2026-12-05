import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createEntitlementHandler} from './entitlement-api.mjs';
test('HTTP entitlement boundary ignores client identity and fails closed',async()=>{
 let bound;
 const db={prepare(){return {bind(id){bound=id;return {all:async()=>({success:true,results:[]})}}}}};
 const handler=createEntitlementHandler({db,catalog:{},authenticate:async r=>r.headers.get('Authorization')==='Bearer test'?{userId:'alice'}:null});
 const url='https://example.test/api/entitlement?userId=bob';
 assert.equal((await handler(new Request(url))).status,401);
 const response=await handler(new Request(url,{headers:{Authorization:'Bearer test'}}));
 assert.equal(response.status,200);assert.equal(bound,'alice');assert.equal(response.headers.get('Cache-Control'),'no-store');assert.equal((await response.json()).isActive,false);
 assert.equal((await handler(new Request(url,{method:'POST'}))).status,405);
 assert.equal((await handler(new Request('https://example.test/other'))).status,404);
 const broken=createEntitlementHandler({db:null,catalog:{},authenticate:async()=>({userId:'alice'})});
 assert.equal((await broken(new Request(url))).status,503);
});
