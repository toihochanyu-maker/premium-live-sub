import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Miniflare} from 'miniflare';
import {createCommerceWorker} from './worker-router.mjs';
import {createPaymentFactory} from './payment-factory.mjs';
test('checkout to verified entitlement using local D1 and simulated external services',async()=>{
 const mf=new Miniflare({modules:true,script:'export default {}',d1Databases:['DB']});
 try{
 const DB=await mf.getD1Database('DB');
 const sql=await readFile(new URL('./schema.sql',import.meta.url),'utf8');
 await DB.batch(sql.split(';').map(s=>s.trim()).filter(Boolean).map(s=>DB.prepare(s)));
 const catalog={basic:{amount:99000,durationMs:2592000000}};
 let order;
 class SDK {
  paymentRequests={create:async input=>{order=input;return {paymentLinkId:'link-1',checkoutUrl:'https://example.com/pay'}}};
  webhooks={verify:async body=>{if(body.signature!=='fixture')throw Error('invalid');return body.data}};
 }
 const jose={createRemoteJWKSet:()=>null,jwtVerify:async token=>({payload:{sub:token}})};
 const worker=createCommerceWorker({jose,catalog,createPayments:createPaymentFactory({PayOS:SDK,plans:catalog})});
 const env={DB,COMMERCE_ENABLED:'true',PAYMENTS_ENABLED:'true',JWT_ISSUER:'issuer',JWT_AUDIENCE:'aud',JWT_JWKS_URL:'https://example.com/jwks',PAYOS_CLIENT_ID:'fixture',PAYOS_API_KEY:'fixture',PAYOS_CHECKSUM_KEY:'fixture',COMMERCE_ORIGIN:'https://example.com'};
 const call=(path,body,token='buyer')=>worker.fetch(new Request('https://example.com'+path,{method:body===undefined?'GET':'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})}),env);
 assert.equal((await call('/api/checkout',{planId:'basic',amount:1})).status,200);
 assert.equal(order.amount,99000);
 assert.equal((await (await call('/api/entitlement')).json()).isActive,false);
 const data={code:'00',currency:'VND',orderCode:order.orderCode,amount:99000,paymentLinkId:'link-1',reference:'ref-1'};
 assert.equal((await call('/api/payos/webhook',{data})).status,400);
 assert.equal((await call('/api/payos/webhook',{signature:'fixture',data:{...data,amount:1}})).status,400);
 for(let i=0;i<2;i++)assert.equal((await call('/api/payos/webhook',{signature:'fixture',data})).status,200);
 assert.equal((await (await call('/api/entitlement')).json()).isActive,true);
 assert.equal((await (await call('/api/entitlement',undefined,'other')).json()).isActive,false);
 assert.equal((await DB.prepare('SELECT COUNT(*) AS n FROM commerce_grants').first()).n,1);
 }finally{await mf.dispose()}
});
