import {commerce} from './payos-adapter.mjs';
import {d1Orders} from './d1-orders.mjs';
export function createPaymentFactory({PayOS,plans}) {
 if(typeof PayOS!=='function')throw new TypeError('SDK required');
 return env=>{
  if(!env.DB||!env.PAYOS_CLIENT_ID||!env.PAYOS_API_KEY||!env.PAYOS_CHECKSUM_KEY||!env.COMMERCE_ORIGIN)throw new Error('Missing payment bindings');
  const payos=new PayOS({clientId:env.PAYOS_CLIENT_ID,apiKey:env.PAYOS_API_KEY,checksumKey:env.PAYOS_CHECKSUM_KEY});
  return commerce({payos,orders:d1Orders(env.DB),plans,origin:env.COMMERCE_ORIGIN});
 };
}
