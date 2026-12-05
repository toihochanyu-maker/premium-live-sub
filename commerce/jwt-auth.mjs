// Pass the installed jose module and trusted issuer configuration at server startup.
export function createJwtAuthenticator({jose,issuer,audience,jwksUrl,algorithms}) {
 if (!issuer || !audience || !Array.isArray(algorithms) || !algorithms.length || algorithms.some(a=>!['RS256','ES256','PS256'].includes(a))) throw new TypeError('Invalid JWT configuration');
 const url=new URL(jwksUrl);
 if(url.protocol!=='https:' || url.username || url.password) throw new TypeError('HTTPS JWKS required');
 const keys=jose.createRemoteJWKSet(url);
 return async request=>{
  const match=/^Bearer ([^\s]+)$/i.exec(request.headers.get('Authorization')||'');
  if(!match || match[1].length>8192) return null;
  const {payload}=await jose.jwtVerify(match[1],keys,{issuer,audience,algorithms,requiredClaims:['sub','exp','iat'],maxTokenAge:'1h'});
  if(typeof payload.sub!=='string'||!payload.sub.trim()) return null;
  return {userId:JSON.stringify([issuer,payload.sub])};
 };
}
