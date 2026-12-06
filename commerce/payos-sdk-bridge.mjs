// SDK instance is injected; no credentials or live requests at import time.
export function createPayOSBridge(client) {
  if (typeof client?.paymentRequests?.create !== 'function' || typeof client?.webhooks?.verify !== 'function') throw new TypeError('Invalid payOS SDK client');
  return Object.freeze({
    async createPaymentLink(order) {
      if (!Number.isSafeInteger(order.orderCode) || order.orderCode <= 0 || !Number.isSafeInteger(order.amount) || order.amount <= 0) throw new TypeError('Invalid order');
      return client.paymentRequests.create(order);
    },
    async verifyPayment(payload) {
      const data = await client.webhooks.verify(payload);
      if (data?.code !== '00' || data.currency !== 'VND' || !Number.isSafeInteger(data.orderCode) || data.orderCode <= 0 || !Number.isSafeInteger(data.amount) || data.amount <= 0 || typeof data.reference !== 'string' || !data.reference.trim()) throw new Error('Invalid verified payment');
      return data;
    }
  });
}
