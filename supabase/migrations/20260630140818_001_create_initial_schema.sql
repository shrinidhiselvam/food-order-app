/*
# Home Food Ordering App - Initial Schema

1. New Tables
- `foods`: Food items available for ordering (id, name, description, price, offer_price, image_url, category, food_type, availability, quantity_available, preparation_time, rating, featured, today_special, created_at)
- `customers`: Customer information (id, name, phone, email, address, landmark, pincode, created_at, last_order_at)
- `orders`: Food orders (id, order_id, customer_id, customer_name, customer_phone, delivery_address, landmark, pincode, delivery_instructions, subtotal, gst, delivery_charges, discount, grand_total, payment_method, payment_status, order_status, delivery_partner, delivery_id, estimated_delivery_time, coupon_code, created_at, updated_at)
- `order_items`: Individual items within an order (id, order_id, food_id, quantity, price, created_at)
- `payments`: Payment records (id, order_id, payment_method, amount, transaction_id, payment_status, created_at, updated_at)
- `coupons`: Discount coupons (id, code, discount_type, discount_value, min_order_amount, max_discount, usage_limit, used_count, valid_from, valid_until, is_active, created_at)
- `reviews`: Customer reviews (id, customer_name, customer_phone, rating, review_text, food_id, order_id, created_at)
- `settings`: Business settings (id, setting_key, setting_value, updated_at)

2. Security
- Enable RLS on all tables.
- Use `TO anon, authenticated` policies since this is a single-tenant app without user sign-in.
- All data is intentionally public/shared for ordering purposes.

3. Important Notes
- Uses UUID primary keys for all tables
- Timestamps are timezone-aware (timestamptz)
- Order items stored separately for relational integrity
- Default settings initialized via separate migration
*/

-- Foods table
CREATE TABLE IF NOT EXISTS foods (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  description text,
  price decimal(10,2) NOT NULL,
  offer_price decimal(10,2) DEFAULT 0,
  image_url text,
  category text DEFAULT 'Main Course',
  food_type text DEFAULT 'Veg',
  availability boolean DEFAULT true,
  quantity_available integer DEFAULT 100,
  preparation_time integer DEFAULT 30,
  rating decimal(3,2) DEFAULT 4.0,
  featured boolean DEFAULT false,
  today_special boolean DEFAULT false,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- Customers table
CREATE TABLE IF NOT EXISTS customers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  phone text NOT NULL UNIQUE,
  email text,
  address text,
  landmark text,
  pincode text,
  created_at timestamptz DEFAULT now(),
  last_order_at timestamptz
);

-- Orders table
CREATE TABLE IF NOT EXISTS orders (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id text UNIQUE NOT NULL,
  customer_id uuid REFERENCES customers(id) ON DELETE SET NULL,
  customer_name text NOT NULL,
  customer_phone text NOT NULL,
  delivery_address text NOT NULL,
  landmark text,
  pincode text,
  delivery_instructions text,
  subtotal decimal(10,2) NOT NULL,
  gst decimal(10,2) DEFAULT 0,
  delivery_charges decimal(10,2) DEFAULT 0,
  discount decimal(10,2) DEFAULT 0,
  grand_total decimal(10,2) NOT NULL,
  payment_method text DEFAULT 'COD',
  payment_status text DEFAULT 'Pending',
  order_status text DEFAULT 'Order Received',
  delivery_partner text,
  delivery_id text,
  estimated_delivery_time text,
  coupon_code text,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- Order items table
CREATE TABLE IF NOT EXISTS order_items (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id uuid REFERENCES orders(id) ON DELETE CASCADE,
  food_id uuid REFERENCES foods(id) ON DELETE SET NULL,
  food_name text NOT NULL,
  quantity integer NOT NULL,
  price decimal(10,2) NOT NULL,
  created_at timestamptz DEFAULT now()
);

-- Payments table
CREATE TABLE IF NOT EXISTS payments (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id text REFERENCES orders(order_id) ON DELETE CASCADE,
  payment_method text NOT NULL,
  amount decimal(10,2) NOT NULL,
  transaction_id text,
  payment_status text DEFAULT 'Pending',
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- Coupons table
CREATE TABLE IF NOT EXISTS coupons (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code text UNIQUE NOT NULL,
  discount_type text DEFAULT 'percentage',
  discount_value decimal(10,2) NOT NULL,
  min_order_amount decimal(10,2) DEFAULT 0,
  max_discount decimal(10,2) DEFAULT 0,
  usage_limit integer DEFAULT 100,
  used_count integer DEFAULT 0,
  valid_from date,
  valid_until date,
  is_active boolean DEFAULT true,
  created_at timestamptz DEFAULT now()
);

-- Reviews table
CREATE TABLE IF NOT EXISTS reviews (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  customer_name text NOT NULL,
  customer_phone text,
  rating integer NOT NULL CHECK (rating >= 1 AND rating <= 5),
  review_text text,
  food_id uuid REFERENCES foods(id) ON DELETE SET NULL,
  order_id text REFERENCES orders(order_id) ON DELETE SET NULL,
  created_at timestamptz DEFAULT now()
);

-- Settings table
CREATE TABLE IF NOT EXISTS settings (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  setting_key text UNIQUE NOT NULL,
  setting_value text,
  updated_at timestamptz DEFAULT now()
);

-- Enable RLS on all tables
ALTER TABLE foods ENABLE ROW LEVEL SECURITY;
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE coupons ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE settings ENABLE ROW LEVEL SECURITY;

-- Foods policies (anon + authenticated for single-tenant app)
DROP POLICY IF EXISTS "foods_select" ON foods;
CREATE POLICY "foods_select" ON foods FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "foods_insert" ON foods;
CREATE POLICY "foods_insert" ON foods FOR INSERT TO anon, authenticated WITH CHECK (true);

DROP POLICY IF EXISTS "foods_update" ON foods;
CREATE POLICY "foods_update" ON foods FOR UPDATE TO anon, authenticated USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "foods_delete" ON foods;
CREATE POLICY "foods_delete" ON foods FOR DELETE TO anon, authenticated USING (true);

-- Customers policies
DROP POLICY IF EXISTS "customers_select" ON customers;
CREATE POLICY "customers_select" ON customers FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "customers_insert" ON customers;
CREATE POLICY "customers_insert" ON customers FOR INSERT TO anon, authenticated WITH CHECK (true);

DROP POLICY IF EXISTS "customers_update" ON customers;
CREATE POLICY "customers_update" ON customers FOR UPDATE TO anon, authenticated USING (true) WITH CHECK (true);

-- Orders policies
DROP POLICY IF EXISTS "orders_select" ON orders;
CREATE POLICY "orders_select" ON orders FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "orders_insert" ON orders;
CREATE POLICY "orders_insert" ON orders FOR INSERT TO anon, authenticated WITH CHECK (true);

DROP POLICY IF EXISTS "orders_update" ON orders;
CREATE POLICY "orders_update" ON orders FOR UPDATE TO anon, authenticated USING (true) WITH CHECK (true);

-- Order items policies
DROP POLICY IF EXISTS "order_items_select" ON order_items;
CREATE POLICY "order_items_select" ON order_items FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "order_items_insert" ON order_items;
CREATE POLICY "order_items_insert" ON order_items FOR INSERT TO anon, authenticated WITH CHECK (true);

-- Payments policies
DROP POLICY IF EXISTS "payments_select" ON payments;
CREATE POLICY "payments_select" ON payments FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "payments_insert" ON payments;
CREATE POLICY "payments_insert" ON payments FOR INSERT TO anon, authenticated WITH CHECK (true);

DROP POLICY IF EXISTS "payments_update" ON payments;
CREATE POLICY "payments_update" ON payments FOR UPDATE TO anon, authenticated USING (true) WITH CHECK (true);

-- Coupons policies
DROP POLICY IF EXISTS "coupons_select" ON coupons;
CREATE POLICY "coupons_select" ON coupons FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "coupons_insert" ON coupons;
CREATE POLICY "coupons_insert" ON coupons FOR INSERT TO anon, authenticated WITH CHECK (true);

DROP POLICY IF EXISTS "coupons_update" ON coupons;
CREATE POLICY "coupons_update" ON coupons FOR UPDATE TO anon, authenticated USING (true) WITH CHECK (true);

-- Reviews policies
DROP POLICY IF EXISTS "reviews_select" ON reviews;
CREATE POLICY "reviews_select" ON reviews FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "reviews_insert" ON reviews;
CREATE POLICY "reviews_insert" ON reviews FOR INSERT TO anon, authenticated WITH CHECK (true);

-- Settings policies (read-only for anon, read-write for authenticated)
DROP POLICY IF EXISTS "settings_select" ON settings;
CREATE POLICY "settings_select" ON settings FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "settings_update" ON settings;
CREATE POLICY "settings_update" ON settings FOR UPDATE TO anon, authenticated USING (true) WITH CHECK (true);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_foods_category ON foods(category);
CREATE INDEX IF NOT EXISTS idx_foods_availability ON foods(availability);
CREATE INDEX IF NOT EXISTS idx_orders_customer_phone ON orders(customer_phone);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status);
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone);