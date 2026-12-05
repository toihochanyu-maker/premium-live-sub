import {test} from 'node:test';
import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync} from 'node:fs';
import {d1Orders} from './d1-orders.mjs';
test('verified ledger rejects mismatches and duplicate references',async()=>{
 const db=new DatabaseSync(':memory:');
 try {
 db.exec(readFileSync(new URL('./schema.sql',import.meta.url),'utf8'));
 const adapter={prepare(sql){return {bind(...args){return {first:async()=>db.prepare(sql).get(...args),sql,args}}}},async batch(items){db.exec('BEGIN');try{const result=items.map(({sql,args})=>sql.startsWith('SELECT')?{results:db.prepare(sql).all(...args)}:{meta:db.prepare(sql).run(...args)});db.exec('COMMIT');return result}catch(e){db.exec('ROLLBACK');throw e}}};
 const orders=d1Orders(adapter);
 const a=await orders.createPending({userId:'a',planId:'monthly',amount:10000,currency:'VND'});
 const b=await orders.createPending({userId:'b',planId:'monthly',amount:10000,currency:'VND'});
 await orders.bindLink(a.orderCode,'a-link');await orders.bindLink(b.orderCode,'b-link');
 const payment={orderCode:a.orderCode,paymentLinkId:'a-link',amount:10000,currency:'VND',reference:'ref'};
 await assert.rejects(orders.fulfillVerifiedOnce({...payment,amount:1}));
 await assert.rejects(orders.fulfillVerifiedOnce({...payment,paymentLinkId:'b-link'}));
 assert.equal((await orders.fulfillVerifiedOnce(payment)).created,true);
 assert.equal((await orders.fulfillVerifiedOnce(payment)).created,false);
 await assert.rejects(orders.fulfillVerifiedOnce({...payment,orderCode:b.orderCode,paymentLinkId:'b-link'}));
 assert.equal(db.prepare('SELECT count(*) AS n FROM commerce_verified_purchases').get().n,1);
 }finally{db.close()}
});
