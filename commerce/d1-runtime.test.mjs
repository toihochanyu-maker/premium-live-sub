import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Miniflare} from 'miniflare';
import {d1Orders} from './d1-orders.mjs';
test('D1 runtime enforces payment identity and exactly-once grants',async()=>{
 const mf=new Miniflare({modules:true,script:'export default {}',d1Databases:['DB']});
 try{
 const db=await mf.getD1Database('DB');
 const sql=await readFile(new URL('./schema.sql',import.meta.url),'utf8');
 await db.batch(sql.split(';').map(s=>s.trim()).filter(Boolean).map(s=>db.prepare(s)));
 const orders=d1Orders(db);
 const {orderCode}=await orders.createPending({userId:'buyer',planId:'basic',amount:99000,currency:'VND'});
 await orders.bindLink(orderCode,'link-1');
 const event={orderCode,paymentLinkId:'link-1',amount:99000,currency:'VND',reference:'ref-1'};
 await assert.rejects(orders.fulfillVerifiedOnce({...event,amount:1}));
 const results=await Promise.all([orders.fulfillVerifiedOnce(event),orders.fulfillVerifiedOnce(event)]);
 assert.equal(results.filter(r=>r.created).length,1);
 const row=await db.prepare('SELECT COUNT(*) AS n FROM commerce_verified_purchases WHERE user_id=?').bind('buyer').first();
 assert.equal(row.n,1);
 }finally{await mf.dispose()}
});
