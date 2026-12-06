import {createEntitlementHandler} from './entitlement-api.mjs';
import {createJwtAuthenticator} from './jwt-auth.mjs';
export function createCommerceWorker({jose,catalog}) {
 return {async fetch(request,env){
  const path=new URL(request.url).pathname;
  if(!path.startsWith('/api/')) return env.ASSETS.fetch(request);
  const error=(status,code)=>Response.json({error:code},{status,headers:{'Cache-Control':'no-store'}});
  if(path!=='/api/entitlement') return error(404,'not_found');
  if(env.COMMERCE_ENABLED!=='true'||!env.DB) return error(503,'commerce_unavailable');
  try{
   const authenticate=createJwtAuthenticator({jose,issuer:env.JWT_ISSUER,audience:env.JWT_AUDIENCE,jwksUrl:env.JWT_JWKS_URL,algorithms:['RS256','ES256']});
   return await createEntitlementHandler({db:env.DB,catalog,authenticate})(request);
  }catch{return error(503,'commerce_unavailable')}
 }};
}
