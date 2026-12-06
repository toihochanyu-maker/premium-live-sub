import test from 'node:test';
import assert from 'node:assert/strict';
import {createPayOSBridge} from './payos-sdk-bridge.mjs';
const valid={code:'00',currency:'VND',orderCode:123,amount:99000,reference:'fixture-123'};
const make=(verify=async()=>valid,create=async order=>order)=>createPayOSBridge({paymentRequests:{create},webhooks:{verify}});
test('valid order forwarded',async()=>assert.deepEqual(await make().createPaymentLink({orderCode:123,amount:99000}),{orderCode:123,amount:99000}));
test('invalid amount rejected before SDK call',async()=>{let calls=0;await assert.rejects(make(undefined,async()=>{calls++}).createPaymentLink({orderCode:123,amount:-1}));assert.equal(calls,0)});
test('only verified data returned',async()=>assert.deepEqual(await make().verifyPayment({data:{amount:1}}),valid));
test('signature rejection propagates',async()=>assert.rejects(make(async()=>{throw Error('invalid signature')}).verifyPayment({})));
for(const [key,value] of Object.entries({code:'01',currency:'USD',orderCode:0,amount:0,reference:''})){
 test('reject invalid '+key,async()=>assert.rejects(make(async()=>({...valid,[key]:value})).verifyPayment({})));
}
