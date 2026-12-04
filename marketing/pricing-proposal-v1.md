# Premium Live Sub — Pricing proposal (Vietnam)

Status: proposed launch pricing; not yet configured in App Store Connect.

Competitor reference captured from the user's prior screenshots/conversation:
- Basic: 400 minutes — 199,000 VND/month; 1,999,000 VND/year
- Pro: 1,200 minutes — 499,000 VND/month; 3,999,000 VND/year
- Max: 3,000 minutes — 999,000 VND/month; 6,999,000 VND/year
- Top-ups: 300 minutes 299,000 VND; 1,000 minutes 599,000 VND; 10,000 minutes 4,999,000 VND

Proposed launch prices (undercut the reference while retaining room for Apple fees and service costs):
| Plan | Monthly | Annual | Monthly allowance |
|---|---:|---:|---:|
| Basic | 99,000 VND | 999,000 VND | 400 minutes |
| Pro | 249,000 VND | 2,490,000 VND | 1,200 minutes |
| Max | 499,000 VND | 4,990,000 VND | 3,000 minutes |

Proposed non-renewing top-ups:
| Pack | Price |
|---|---:|
| 300 minutes | 149,000 VND |
| 1,000 minutes | 299,000 VND |
| 10,000 minutes | 2,490,000 VND |

Agreed free tier target: 20 minutes per month, plus a one-time 10-minute welcome bonus for the first month. This is a product decision, not yet implemented as an entitlement.

Important implementation gates:
1. Add reliable audio-duration metering and monthly quota enforcement for Free (20 min/month + 10-minute first-month welcome bonus) and paid plans before advertising minute allowances.
2. Implement consumable top-up balance and transaction reconciliation before selling minute packs.
3. Create matching App Store Connect product IDs and localized metadata; prices are configured in App Store Connect, not hard-coded in the app.
4. Test StoreKit purchase, renewal, expiry, refund/revocation, restore, family/device behavior, and offline states.
5. Show full billing amount, renewal period, Terms of Use, Privacy Policy, and Restore Purchases in the paywall.

StoreKit subscription product IDs currently scaffolded in code:
- com.martinfournier.livesub.basic.monthly
- com.martinfournier.livesub.basic.yearly
- com.martinfournier.livesub.pro.monthly
- com.martinfournier.livesub.pro.yearly
- com.martinfournier.livesub.max.monthly
- com.martinfournier.livesub.max.yearly

No App Store Connect products have been created by this repository change. No real charges can occur until products are configured and the app is signed and distributed.
