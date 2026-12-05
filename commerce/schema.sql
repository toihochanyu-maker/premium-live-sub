CREATE TABLE IF NOT EXISTS commerce_orders (
 order_code INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id TEXT NOT NULL,
 plan_id TEXT NOT NULL,
 amount INTEGER NOT NULL CHECK(amount > 0),
 currency TEXT NOT NULL CHECK(currency = 'VND'),
 payment_link_id TEXT UNIQUE,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS commerce_grants (
 order_code INTEGER PRIMARY KEY REFERENCES commerce_orders(order_code),
 reference TEXT NOT NULL UNIQUE CHECK(length(reference)>0),
 granted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS commerce_orders_user ON commerce_orders(user_id);
CREATE VIEW IF NOT EXISTS commerce_verified_purchases AS
 SELECT o.user_id,o.plan_id,o.order_code,g.granted_at
 FROM commerce_orders o JOIN commerce_grants g USING(order_code);
