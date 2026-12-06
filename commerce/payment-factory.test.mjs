import test from 'node:test';
import assert from 'node:assert/strict';
import {createPaymentFactory} from './payment-factory.mjs';
const env={DB:{},PAYOS_CLIENT_ID:'fixture',PAYOS_API_KEY:'fixture',PAYOS_CHECKSUM_KEY:'fixture',COMMERCE_ORIGIN:'https://example.com'};
class SDK {
 constructor(options){assert.deepEqual(options,{clientId:'fixture',apiKey:'fixture',checksumKey:'fixture'});this.paymentRequests={create:async()=>{throw Error('unexpected network')}};this.webhooks={verify:async()=>{throw Error('unexpected network')}};}
}
const factory=createPaymentFactory({PayOS:SDK,plans:{}});
test('constructs payment adapter without network',()=>{const p=factory(env);assert.equal(typeof p.checkout,'function');assert.equal(typeof p.webhook,'function')});
for(const key of Object.keys(env))test('reject missing '+key,()=>{const copy={...env};delete copy[key];assert.throws(()=>factory(copy),/Missing payment bindings/)});
test('reject insecure origin',()=>assert.throws(()=>factory({...env,COMMERCE_ORIGIN:'http://example.com'}),/HTTPS required/));
