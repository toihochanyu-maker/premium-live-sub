import * as jose from 'jose';
import {PayOS} from '@payos/node';
import {createCommerceWorker} from './worker-router.mjs';
import {createPaymentFactory} from './payment-factory.mjs';
// No production catalog approved yet. Keep both gates locked.
const catalog=Object.freeze({});
const worker=createCommerceWorker({jose,catalog,createPayments:createPaymentFactory({PayOS,plans:catalog})});
export default {fetch(request,env){return worker.fetch(request,{...env,COMMERCE_ENABLED:'false',PAYMENTS_ENABLED:'false'});}};
