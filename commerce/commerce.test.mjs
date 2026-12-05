import {test} from 'node:test';
import assert from 'node:assert/strict';
import {commerce} from './payos-adapter.mjs';
function fixture(){
 const grants=new Set(); const calls=[];
 const data={code:'00',currency:'VND',orderCode:1,paymentLinkId:'link',amount:10000,reference:'ref'};
 const orders={createPending:async x=>{calls.push(x);return {orderCode:1}},bindLink:async()=>{},fulfillVerifiedOnce:async x=>{if(x.amount!==10000||x.paymentLinkId!=='link')throw Error('mismatch');const created=!grants.has(x.orderCode);grants.add(x.orderCode);return {accepted:true,created}}};
 const payos={paymentRequests:{create:async()=>({paymentLinkId:'link',checkoutUrl:'https://example.com/pay'})},webhooks:{verify:async x=>{if(!x.valid)throw Error('signature');return {...data,...x.data}}}};
 return {api:commerce({payos,orders,plans:{monthly:{amount:10000}},origin:'https://example.com'}),calls,grants};
}
test('checkout uses server price',async()=>{const {api,calls}=fixture();await api.checkout('u','monthly');assert.equal(calls[0].amount,10000)});
test('unknown plan rejected',async()=>{await assert.rejects(fixture().api.checkout('u','unknown'))});
test('missing user rejected',async()=>{await assert.rejects(fixture().api.checkout(null,'monthly'))});
test('invalid signature rejected',async()=>{const {api,grants}=fixture();await assert.rejects(api.webhook({}));assert.equal(grants.size,0)});
test('wrong amount rejected by repository',async()=>{await assert.rejects(fixture().api.webhook({valid:true,data:{amount:1}}))});
test('wrong currency rejected',async()=>{await assert.rejects(fixture().api.webhook({valid:true,data:{currency:'USD'}}))});
test('failed payment rejected',async()=>{await assert.rejects(fixture().api.webhook({valid:true,data:{code:'01'}}))});
test('duplicate delegated to idempotent repository',async()=>{const {api,grants}=fixture();assert.equal((await api.webhook({valid:true})).created,true);assert.equal((await api.webhook({valid:true})).created,false);assert.equal(grants.size,1)});
