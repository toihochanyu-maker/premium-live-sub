// Server-side only. Catalog durations must come from approved configuration.
// Input rows must be verified, non-revoked purchases for the authenticated user.
export function calculateEntitlement(rows, catalog, now = Date.now()) {
 if (!Number.isFinite(now)) throw new TypeError('Invalid clock');
 let expiry = 0;
 const seen = new Set();
 const sorted = rows.map(row => ({...row, time: Date.parse(String(row.granted_at).replace(' ', 'T').replace(/^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)$/, '$1Z'))})).sort((a,b)=>a.time-b.time);
 for (const row of sorted) {
  if (row.revoked || !Number.isFinite(row.time) || row.time > now || !Number.isSafeInteger(row.order_code) || seen.has(row.order_code)) continue;
  if (!Object.hasOwn(catalog,row.plan_id)) continue;
  const duration = catalog[row.plan_id].durationMs;
  if (duration !== null && (!Number.isSafeInteger(duration) || duration <= 0)) continue;
  seen.add(row.order_code);
  if (duration === null) return {isActive:true,expiresAt:null};
  expiry = Math.max(expiry,row.time)+duration;
 }
 return {isActive:expiry>now,expiresAt:expiry || null};
}
