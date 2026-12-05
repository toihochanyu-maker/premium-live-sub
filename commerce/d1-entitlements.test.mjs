import {test} from 'node:test';
import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync} from 'node:fs';
import {readEntitlement} from './d1-entitlements.mjs';
test('verified purchases are isolated by authenticated user',async()=>{
 const db=new DatabaseSync(':memory:');
 try {
 db.exec(readFileSync(new URL('./schema.sql',import.meta.url),'utf8'));
 db.exec("INSERT INTO commerce_orders(user_id,plan_id,amount,currency) VALUES ('alice','monthly',100,'VND'),('bob','monthly',100,'VND'); INSERT INTO commerce_grants(order_code,reference,granted_at) VALUES (1,'ref','2026-01-01 00:00:00')");
 const adapter={prepare(sql){return {bind(...args){return {all:async()=>({success:true,results:db.prepare(sql).all(...args)})}}}}};
 const catalog={monthly:{durationMs:30*86400000}}, now=Date.parse('2026-01-02T00:00:00Z');
 assert.equal((await readEntitlement(adapter,'alice',catalog,now)).isActive,true);
 assert.equal((await readEntitlement(adapter,'bob',catalog,now)).isActive,false);
 assert.equal((await readEntitlement(adapter,"alice' OR 1=1 --",catalog,now)).isActive,false);
 await assert.rejects(readEntitlement(adapter,'',catalog,now));
 }finally{db.close()}
});
test('database failure is not treated as valid entitlement',async()=>{
 const db={prepare(){return {bind(){return {all:async()=>({success:false})}}}}};
 await assert.rejects(readEntitlement(db,'alice',{}));
});
