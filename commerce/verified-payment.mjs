// No public route or live payment activation here.
export function createVerifiedPaymentHandler({bridge,orders}) {
 return async function fulfill(payload) {
  const data=await bridge.verifyPayment(payload);
  return orders.fulfillVerifiedOnce({
   orderCode:data.orderCode,
   paymentLinkId:data.paymentLinkId,
   amount:data.amount,
   currency:data.currency,
   reference:data.reference
  });
 };
}
