import {createCommerceWorker} from './worker-router.mjs';
// Prelaunch only: no approved production catalog or authentication binding yet.
const worker=createCommerceWorker({jose:null,catalog:Object.freeze({})});
export default {fetch(request,env){return worker.fetch(request,{...env,COMMERCE_ENABLED:'false'});}};
