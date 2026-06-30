/*
# Default Settings and Sample Data

1. Settings Insertion
- Business name, tagline, contact info
- Delivery charges, GST percentage
- Business hours
- UPI ID for payments
- Social media links

2. Sample Foods
- Breakfast items
- Lunch items
- Dinner items
- Snacks
- Beverages

3. Sample Coupons
- WELCOME10: 10% off for new customers
- SPECIAL20: 20% off on orders above 500

4. Sample Reviews
- Positive customer reviews

5. Important Notes
- Uses INSERT with ON CONFLICT DO NOTHING for idempotency
- Sample images use Pexels URLs
- Default settings match original Python app
*/

-- Insert default settings
INSERT INTO settings (setting_key, setting_value) VALUES
('business_name', 'Home Kitchen'),
('business_tagline', 'Delicious Home-Cooked Food Delivered to Your Door'),
('phone_number', '+91 9876543210'),
('whatsapp_number', '+919876543210'),
('instagram_link', 'https://instagram.com/homekitchen'),
('facebook_link', 'https://facebook.com/homekitchen'),
('upi_id', 'homekitchen@upi'),
('delivery_charges', '30'),
('free_delivery_above', '500'),
('gst_percentage', '5'),
('opening_time', '09:00'),
('closing_time', '22:00'),
('delivery_areas', 'Downtown,Westside,Northgate,Southcity,Eastend'),
('minimum_order_amount', '100'),
('estimated_delivery_time', '45'),
('business_address', '123, Food Street, City Center'),
('business_email', 'order@homekitchen.com'),
('about_business', 'We serve authentic home-cooked meals prepared with love and fresh ingredients.'),
('currency_symbol', '₹')
ON CONFLICT (setting_key) DO NOTHING;

-- Insert sample foods
INSERT INTO foods (name, description, price, offer_price, image_url, category, food_type, availability, quantity_available, preparation_time, rating, featured, today_special) VALUES
('Paneer Butter Masala', 'Cottage cheese cubes in rich tomato and butter gravy', 220, 180, 'https://images.pexels.com/photos/2474661/pexels-photo-2474661.jpeg?auto=compress&cs=tinysrgb&w=500', 'Main Course', 'Veg', true, 50, 25, 4.5, true, false),
('Dal Tadka', 'Yellow lentils tempered with aromatic spices and ghee', 150, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Main Course', 'Veg', true, 80, 20, 4.3, false, false),
('Chicken Biryani', 'Fragrant basmati rice with tender chicken pieces and aromatic spices', 280, 240, 'https://images.pexels.com/photos/12737656/pexels-photo-12737656.jpeg?auto=compress&cs=tinysrgb&w=500', 'Main Course', 'Non-Veg', true, 30, 35, 4.7, true, true),
('Vegetable Pulao', 'Basmati rice cooked with fresh vegetables and whole spices', 180, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Main Course', 'Veg', true, 60, 25, 4.2, false, false),
('Butter Chicken', 'Tender chicken in creamy tomato and butter sauce', 260, 220, 'https://images.pexels.com/photos/7625114/pexels-photo-7625114.jpeg?auto=compress&cs=tinysrgb&w=500', 'Main Course', 'Non-Veg', true, 40, 30, 4.6, true, false),
('Masala Dosa', 'Crispy rice crepe served with sambar and coconut chutney', 120, 0, 'https://images.pexels.com/photos/1529120/pexels-photo-1529120.jpeg?auto=compress&cs=tinysrgb&w=500', 'Breakfast', 'Veg', true, 70, 15, 4.4, false, true),
('Idli Sambar', 'Steamed rice cakes served with vegetable sambar', 100, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Breakfast', 'Veg', true, 80, 10, 4.3, false, false),
('Poha', 'Flattened rice with onions, peas and peanuts', 80, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Breakfast', 'Veg', true, 90, 10, 4.1, false, false),
('Thali (Veg)', 'Complete meal with rice, dal, sabzi, roti, curd and pickle', 250, 200, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Lunch', 'Veg', true, 45, 20, 4.5, true, false),
('Thali (Non-Veg)', 'Complete meal with rice, chicken curry, roti, salad and pickle', 320, 280, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Lunch', 'Non-Veg', true, 35, 25, 4.6, true, false),
('Samosa (2 pcs)', 'Crispy pastry with spiced potato filling', 50, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Snacks', 'Veg', true, 100, 15, 4.2, false, false),
('Pakora (6 pcs)', 'Deep fried vegetable fritters', 60, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Snacks', 'Veg', true, 100, 15, 4.1, false, false),
('Gulab Jamun (2 pcs)', 'Soft milk dumplings in sugar syrup', 60, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Dessert', 'Veg', true, 80, 10, 4.4, false, false),
('Rasgulla (2 pcs)', 'Soft cottage cheese dumplings in sugar syrup', 50, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Dessert', 'Veg', true, 80, 10, 4.3, false, false),
('Masala Chai', 'Traditional Indian spiced tea', 30, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Beverages', 'Veg', true, 150, 5, 4.5, false, false),
('Lassi', 'Sweet yogurt drink', 50, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Beverages', 'Veg', true, 100, 5, 4.3, false, false),
('Roti (4 pcs)', 'Whole wheat Indian bread', 40, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Main Course', 'Veg', true, 200, 10, 4.0, false, false),
('Jeera Rice', 'Basmati rice tempered with cumin seeds', 120, 0, 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500', 'Main Course', 'Veg', true, 100, 15, 4.2, false, false)
ON CONFLICT DO NOTHING;

-- Insert sample coupons
INSERT INTO coupons (code, discount_type, discount_value, min_order_amount, max_discount, usage_limit, is_active) VALUES
('WELCOME10', 'percentage', 10, 200, 50, 1000, true),
('SPECIAL20', 'percentage', 20, 500, 100, 500, true),
('FLAT50', 'fixed', 50, 300, 50, 200, true)
ON CONFLICT (code) DO NOTHING;

-- Insert sample reviews
INSERT INTO reviews (customer_name, customer_phone, rating, review_text) VALUES
('Priya Sharma', '+919876543210', 5, 'Amazing food! Tastes just like home-cooked meals. The Paneer Butter Masala was absolutely delicious.'),
('Rahul Patel', '+919876543211', 4, 'Great biryani! Will definitely order again. Delivery was also on time.'),
('Anjali Gupta', '+919876543212', 5, 'Best home food delivery in the area. The thali was filling and tasty.'),
('Vikram Singh', '+919876543213', 4, 'Good quality food at reasonable prices. The dosas were crispy and fresh.'),
('Meera Nair', '+919876543214', 5, 'Love the authentic taste! Will recommend to friends and family.')
ON CONFLICT DO NOTHING;