import test from 'node:test';
import assert from 'node:assert/strict';
import {createAppleVerifier} from './apple-verifier-factory.mjs';
let args;
class Verifier {constructor(...a){args=a;}}
const base={SignedDataVerifier:Verifier,roots:[Buffer.from('fixture')],bundleId:'com.premiumlivesub.app',environment:'Production',appAppleId:123,catalog:{}};
test('production enables online checks and binds app identity',()=>{createAppleVerifier(base);assert.deepEqual(args,[base.roots,true,'Production',base.bundleId,123]);});
test('sandbox omits production app ID',()=>{createAppleVerifier({...base,environment:'Sandbox'});assert.equal(args[4],undefined);assert.equal(args[1],true);});
for(const patch of [{roots:[]},{roots:['untrusted input']},{environment:'LocalTesting'},{appAppleId:0},{appAppleId:undefined},{bundleId:''}]) test('reject '+JSON.stringify(patch),()=>assert.throws(()=>createAppleVerifier({...base,...patch})));
