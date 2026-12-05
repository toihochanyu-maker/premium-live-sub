// Server-only adapter; no production activation or changes to V6.20.
// Inject official @payos/node PayOS client and a durable order repository.
export function commerce({payos, orders, plans, origin}) {
  const base = new URL(origin);
  if (base.protocol !== 'https:') throw new Error('HTTPS required');
  return {
    async checkout(userId, planId) {
      if (!userId || !Object.hasOwn(plans, planId)) throw new Error('Invalid checkout');
      const amount = plans[planId].amount;
      if (!Number.isSafeInteger(amount) || amount <= 0) throw new Error('Invalid price');
      const order = await orders.createPending({userId, planId, amount, currency:'VND'});
      const link = await payos.paymentRequests.create({
        orderCode: order.orderCode, amount, description:'Premium Live Sub',
        returnUrl: new URL('/payment/return',base).href,
        cancelUrl: new URL('/payment/cancel',base).href
      });
      await orders.bindLink(order.orderCode, link.paymentLinkId);
      return {checkoutUrl:link.checkoutUrl};
    },
    async webhook(body) {
      const data = await payos.webhooks.verify(body);
      if (data.code !== '00' || data.currency !== 'VND') throw new Error('Invalid payment');
      // Repository must atomically match order code, link ID, amount, currency,
      // pending status and unique reference; grant entitlement exactly once.
      return orders.fulfillVerifiedOnce({
        orderCode:data.orderCode, paymentLinkId:data.paymentLinkId,
        amount:data.amount, currency:data.currency, reference:data.reference
      });
    }
  };
}
