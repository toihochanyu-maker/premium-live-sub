import test from 'node:test';
import assert from 'node:assert/strict';
import {createAppleTransactionBridge} from './apple-transaction-bridge.mjs';
const token='12345678-1234-1234-1234-123456789abc';
const base={bundleId:'com.premiumlivesub.app',environment:'Production',appAccountToken:token,productId:'basic',type:'Auto-Renewable Subscription',transactionId:'1',originalTransactionId:'1',expiresDate:2000,signedDate:1000};
const bridge=(patch={})=>createAppleTransactionBridge({verifier:{verifyAndDecodeTransaction:async()=>({...base,...patch})},bundleId:base.bundleId,environment:'Production',catalog:{basic:{}}});
test('verified transaction mapped',async()=>assert.equal((await bridge()('signed',token)).productId,'basic'));
for(const patch of [{environment:'Sandbox'},{bundleId:'other'},{appAccountToken:'other'},{productId:'unknown'},{type:'Consumable'},{expiresDate:NaN}]){
 test('reject mismatch '+Object.keys(patch)[0],async()=>assert.rejects(bridge(patch)('signed',token)));
}
test('preserve revocation',async()=>assert.equal((await bridge({revocationDate:1500})('signed',token)).revokedAt,1500));
