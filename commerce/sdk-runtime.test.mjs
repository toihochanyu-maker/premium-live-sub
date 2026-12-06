import test from 'node:test';
import assert from 'node:assert/strict';
import {PayOS} from '@payos/node';
test('official SDK verifies signed fixture and rejects tampering',async()=>{
 const sdk=new PayOS({clientId:'fixture',apiKey:'fixture',checksumKey:'fixture-secret'});
 const data={orderCode:123,amount:99000,description:'Premium',accountNumber:'12345678',transactionDateTime:'2026-12-06 09:00:00',counterAccountBankId:'',counterAccountBankName:'',counterAccountName:'',counterAccountNumber:'',virtualAccountName:'',virtualAccountNumber:'',reference:'fixture',currency:'VND',paymentLinkId:'fixture-link',code:'00',desc:'success'};
 const signature=await sdk.crypto.createSignatureFromObj(data,'fixture-secret');
 const body={code:'00',desc:'success',success:true,data,signature};
 assert.equal((await sdk.webhooks.verify(body)).amount,99000);
 await assert.rejects(sdk.webhooks.verify({...body,data:{...data,amount:1}}));
});
