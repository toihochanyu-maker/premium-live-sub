// Accept an Apple SignedDataVerifier instance configured by trusted server code.
export function createAppleTransactionBridge({verifier,bundleId,environment,catalog}){
 if(!['Production','Sandbox'].includes(environment)||!bundleId||!verifier||!catalog) throw new Error('invalid configuration');
 return async function verify(signedTransaction,expectedToken){
  if(typeof signedTransaction!=='string'||!signedTransaction||typeof expectedToken!=='string'||!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(expectedToken)) throw new Error('invalid input');
  const t=await verifier.verifyAndDecodeTransaction(signedTransaction);
  if(t.bundleId!==bundleId||t.environment!==environment||t.appAccountToken?.toLowerCase()!==expectedToken.toLowerCase()||!Object.hasOwn(catalog,t.productId)||t.type!=='Auto-Renewable Subscription') throw new Error('transaction mismatch');
  if(!t.transactionId||!t.originalTransactionId||!Number.isSafeInteger(t.expiresDate)||!Number.isSafeInteger(t.signedDate)) throw new Error('invalid transaction');
  return {transactionId:t.transactionId,originalTransactionId:t.originalTransactionId,productId:t.productId,expiresAt:t.expiresDate,signedAt:t.signedDate,revokedAt:t.revocationDate??null,upgraded:t.isUpgraded===true};
 };
}
