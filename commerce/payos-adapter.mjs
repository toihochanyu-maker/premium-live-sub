import {createVerifiedPaymentHandler} from './verified-payment.mjs';
import {createPayOSBridge} from './payos-sdk-bridge.mjs';
// Server-only adapter; no production activation or changes to V6.20.
// Inject official @payos/node PayOS client and a durable order repository.
export function commerce({payos, orders, plans, origin}) {
  const base = new URL(origin);
  if (base.protocol !== 'https:') throw new Error('HTTPS required');
  const bridge=createPayOSBridge(payos);
  const fulfill=createVerifiedPaymentHandler({bridge,orders});
  return {
    async checkout(userId, planId) {
      if (!userId || !Object.hasOwn(plans, planId)) throw new Error('Invalid checkout');
      const amount = plans[planId].amount;
      if (!Number.isSafeInteger(amount) || amount <= 0) throw new Error('Invalid price');
      const order = await orders.createPending({userId, planId, amount, currency:'VND'});
      const link = await bridge.createPaymentLink({
        orderCode: order.orderCode, amount, description:'Premium Live Sub',
        returnUrl: new URL('/payment/return',base).href,
        cancelUrl: new URL('/payment/cancel',base).href
      });
      await orders.bindLink(order.orderCode, link.paymentLinkId);
      return {checkoutUrl:link.checkoutUrl};
    },
    async webhook(body) { return fulfill(body); }
  };
}
