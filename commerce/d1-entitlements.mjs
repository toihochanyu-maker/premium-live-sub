import {calculateEntitlement} from './entitlements.mjs';
// Internal server function: caller must supply authenticated principal, never a client-selected user ID.
export async function readEntitlement(db, authenticatedUserId, catalog, now = Date.now()) {
 if (typeof authenticatedUserId !== 'string' || !authenticatedUserId.trim()) throw new TypeError('Authentication required');
 const response = await db.prepare('SELECT order_code, plan_id, granted_at FROM commerce_verified_purchases WHERE user_id = ? ORDER BY granted_at, order_code').bind(authenticatedUserId).all();
 if (!response.success || !Array.isArray(response.results)) throw new Error('Purchase lookup failed');
 return calculateEntitlement(response.results, catalog, now);
}
