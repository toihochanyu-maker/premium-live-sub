export function d1Orders(db) {
 return {
  async createPending({userId,planId,amount,currency}) {
   const row=await db.prepare('INSERT INTO commerce_orders(user_id,plan_id,amount,currency) VALUES(?,?,?,?) RETURNING order_code').bind(userId,planId,amount,currency).first();
   return {orderCode:row.order_code};
  },
  async bindLink(orderCode,linkId) {
   if(typeof linkId!=='string'||!linkId) throw new Error('Missing link');
   const row=await db.prepare('UPDATE commerce_orders SET payment_link_id=? WHERE order_code=? AND (payment_link_id IS NULL OR payment_link_id=?) RETURNING order_code').bind(linkId,orderCode,linkId).first();
   if(!row) throw new Error('Order binding failed');
  },
  async fulfillVerifiedOnce({orderCode,paymentLinkId,amount,currency,reference}) {
   if(!Number.isSafeInteger(orderCode)||!Number.isSafeInteger(amount)||amount<=0||currency!=='VND'||typeof reference!=='string'||!reference||typeof paymentLinkId!=='string'||!paymentLinkId) throw new Error('Invalid payment');
   const [insert,select]=await db.batch([
    db.prepare('INSERT INTO commerce_grants(order_code,reference) SELECT order_code,? FROM commerce_orders WHERE order_code=? AND payment_link_id=? AND amount=? AND currency=? ON CONFLICT DO NOTHING').bind(reference,orderCode,paymentLinkId,amount,currency),
    db.prepare('SELECT g.order_code FROM commerce_grants g JOIN commerce_orders o USING(order_code) WHERE g.order_code=? AND g.reference=? AND o.payment_link_id=? AND o.amount=? AND o.currency=?').bind(orderCode,reference,paymentLinkId,amount,currency)
   ]);
   if(!select.results.length) throw new Error('Payment mismatch or unbound order');
   return {accepted:true,created:insert.meta.changes===1};
  }
 };
}
