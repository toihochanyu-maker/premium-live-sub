import {createEntitlementHandler} from './entitlement-api.mjs';
import {createJwtAuthenticator} from './jwt-auth.mjs';
export function createCommerceWorker({jose,catalog,createPayments}) {
 return {async fetch(request,env){
  const path=new URL(request.url).pathname;
  if(!path.startsWith('/api/')) return env.ASSETS.fetch(request);
  const error=(status,code)=>Response.json({error:code},{status,headers:{'Cache-Control':'no-store'}});
  if(!['/api/entitlement','/api/checkout','/api/payos/webhook'].includes(path)) return error(404,'not_found');
  if(env.COMMERCE_ENABLED!=='true'||!env.DB) return error(503,'commerce_unavailable');
  try{
   if(path!=='/api/entitlement'){
    if(env.PAYMENTS_ENABLED!=='true'||!createPayments) return error(503,'payments_unavailable');
    if(request.method!=='POST') return error(405,'method_not_allowed');
    const payments=createPayments(env);
    if(path==='/api/payos/webhook'){
     try{await payments.webhook(await request.json());return Response.json({success:true});}
     catch{return error(400,'payment_rejected');}
    }
    const authenticate=createJwtAuthenticator({jose,issuer:env.JWT_ISSUER,audience:env.JWT_AUDIENCE,jwksUrl:env.JWT_JWKS_URL,algorithms:['RS256','ES256']});
    let user;try{user=await authenticate(request);}catch{return error(401,'unauthorized');}
    if(!user)return error(401,'unauthorized');
    const body=await request.json();
    if(typeof body?.planId!=='string'||!Object.hasOwn(catalog,body.planId))return error(400,'invalid_plan');
    return Response.json(await payments.checkout(user.userId,body.planId),{headers:{'Cache-Control':'no-store'}});
   }
   const authenticate=createJwtAuthenticator({jose,issuer:env.JWT_ISSUER,audience:env.JWT_AUDIENCE,jwksUrl:env.JWT_JWKS_URL,algorithms:['RS256','ES256']});
   return await createEntitlementHandler({db:env.DB,catalog,authenticate})(request);
  }catch{return error(503,'commerce_unavailable')}
 }};
}
