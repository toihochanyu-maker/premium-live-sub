import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as jose from 'jose';
import {createJwtAuthenticator} from './jwt-auth.mjs';
test('real signatures, issuer, audience and expiry',async()=>{
 const {publicKey,privateKey}=await jose.generateKeyPair('ES256',{extractable:true});
 const other=await jose.generateKeyPair('ES256');
 const jwk=await jose.exportJWK(publicKey);
 const auth=createJwtAuthenticator({jose:{...jose,createRemoteJWKSet:()=>jose.createLocalJWKSet({keys:[jwk]})},issuer:'https://issuer.example',audience:'premium',jwksUrl:'https://issuer.example/keys',algorithms:['ES256']});
 const token=(key=privateKey,issuer='https://issuer.example',audience='premium',expiry='5m')=>new jose.SignJWT({}).setProtectedHeader({alg:'ES256'}).setSubject('alice').setIssuer(issuer).setAudience(audience).setIssuedAt().setExpirationTime(expiry).sign(key);
 const request=t=>new Request('https://app.example/api/entitlement',{headers:{Authorization:'Bearer '+t}});
 assert.deepEqual(await auth(request(await token())),{userId:JSON.stringify(['https://issuer.example','alice'])});
 for(const t of [await token(other.privateKey),await token(privateKey,'https://wrong.example'),await token(privateKey,undefined,'wrong'),await token(privateKey,undefined,undefined,'-1s')]) await assert.rejects(auth(request(t)));
 assert.equal(await auth(new Request('https://app.example')),null);
});
