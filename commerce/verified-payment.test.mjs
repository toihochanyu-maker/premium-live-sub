import test from 'node:test';
import assert from 'node:assert/strict';
import {createVerifiedPaymentHandler} from './verified-payment.mjs';
const data={orderCode:123,paymentLinkId:'link-123',amount:99000,currency:'VND',reference:'ref-123'};
test('fulfillment receives only verified payment fields',async()=>{
 const handler=createVerifiedPaymentHandler({bridge:{verifyPayment:async()=>({...data,extra:'ignored'})},orders:{fulfillVerifiedOnce:async input=>{assert.deepEqual(input,data);return {accepted:true,created:true}}}});
 assert.deepEqual(await handler({amount:1}),{accepted:true,created:true});
});
test('invalid signature never reaches fulfillment',async()=>{
 let calls=0;
 const handler=createVerifiedPaymentHandler({bridge:{verifyPayment:async()=>{throw Error('invalid signature')}},orders:{fulfillVerifiedOnce:async()=>{calls++}}});
 await assert.rejects(handler({}),/invalid signature/);assert.equal(calls,0);
});
test('duplicate result preserved',async()=>{
 const handler=createVerifiedPaymentHandler({bridge:{verifyPayment:async()=>data},orders:{fulfillVerifiedOnce:async()=>({accepted:true,created:false})}});
 assert.deepEqual(await handler({}),{accepted:true,created:false});
});
test('database mismatch rejects webhook',async()=>{
 const handler=createVerifiedPaymentHandler({bridge:{verifyPayment:async()=>data},orders:{fulfillVerifiedOnce:async()=>{throw Error('Payment mismatch')}}});
 await assert.rejects(handler({}),/Payment mismatch/);
});
