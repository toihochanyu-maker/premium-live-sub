import {createAppleTransactionBridge} from './apple-transaction-bridge.mjs';
export function createAppleVerifier({SignedDataVerifier,roots,bundleId,environment,appAppleId,catalog}){
 if(!Array.isArray(roots)||!roots.length||!roots.every(r=>Buffer.isBuffer(r)&&r.length>0)) throw new Error('missing trusted roots');
 if(!['Production','Sandbox'].includes(environment)||!bundleId) throw new Error('invalid Apple configuration');
 if(environment==='Production'&&(!Number.isSafeInteger(appAppleId)||appAppleId<=0)) throw new Error('missing Apple app ID');
 const verifier=new SignedDataVerifier(roots,true,environment,bundleId,environment==='Production'?appAppleId:undefined);
 return createAppleTransactionBridge({verifier,bundleId,environment,catalog});
}
