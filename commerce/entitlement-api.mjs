import {readEntitlement} from './d1-entitlements.mjs';
// authenticate must verify the session cryptographically and return a stable user ID.
export function createEntitlementHandler({db,catalog,authenticate}) {
 if(typeof authenticate !== 'function') throw new TypeError('Authenticator required');
 const json=(body,status)=>Response.json(body,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
 return async function(request){
  if(new URL(request.url).pathname !== '/api/entitlement') return json({error:'not_found'},404);
  if(request.method !== 'GET') return json({error:'method_not_allowed'},405);
  let principal;
  try { principal=await authenticate(request); } catch { return json({error:'unauthorized'},401); }
  if(typeof principal?.userId !== 'string' || !principal.userId.trim()) return json({error:'unauthorized'},401);
  try { return json(await readEntitlement(db,principal.userId,catalog),200); }
  catch { return json({error:'temporarily_unavailable'},503); }
 };
}
