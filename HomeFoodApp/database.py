"""
Database Module for Home Food Ordering Application
Handles all SQLite database operations including CRUD operations
for foods, orders, customers, payments, settings, and delivery.
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple
import json
import bcrypt


class Database:
    """SQLite Database handler for HomeFoodApp"""

    def __init__(self, db_path: str = "database/food.db"):
        """Initialize database connection"""
        self.db_path = db_path
        self._ensure_database_directory()
        self.conn = None
        self._connect()
        self._create_tables()
        self._initialize_default_settings()

    def _ensure_database_directory(self):
        """Create database directory if it doesn't exist"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)

    def _connect(self):
        """Establish database connection"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self._create_tables()
        except sqlite3.Error as e:
            raise Exception(f"Database connection error: {e}")

    def _create_tables(self):
        """Create all required tables"""
        cursor = self.conn.cursor()

        # Foods table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                offer_price REAL DEFAULT 0,
                image_path TEXT,
                category TEXT DEFAULT 'Main Course',
                food_type TEXT DEFAULT 'Veg',
                availability INTEGER DEFAULT 1,
                quantity_available INTEGER DEFAULT 100,
                preparation_time INTEGER DEFAULT 30,
                rating REAL DEFAULT 4.0,
                featured INTEGER DEFAULT 0,
                today_special INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Customers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE,
                email TEXT,
                address TEXT,
                landmark TEXT,
                pincode TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_order_at TIMESTAMP
            )
        ''')

        # Orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT UNIQUE NOT NULL,
                customer_id INTEGER,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                delivery_address TEXT NOT NULL,
                landmark TEXT,
                pincode TEXT,
                delivery_instructions TEXT,
                items_json TEXT NOT NULL,
                subtotal REAL NOT NULL,
                gst REAL DEFAULT 0,
                delivery_charges REAL DEFAULT 0,
                discount REAL DEFAULT 0,
                grand_total REAL NOT NULL,
                payment_method TEXT DEFAULT 'COD',
                payment_status TEXT DEFAULT 'Pending',
                order_status TEXT DEFAULT 'Order Received',
                delivery_partner TEXT,
                delivery_id TEXT,
                estimated_delivery_time TEXT,
                coupon_code TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        ''')

        # Payments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                amount REAL NOT NULL,
                transaction_id TEXT,
                payment_status TEXT DEFAULT 'Pending',
                qr_code_path TEXT,
                upi_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            )
        ''')

        # Settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE NOT NULL,
                setting_value TEXT,
                setting_type TEXT DEFAULT 'string',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Delivery table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS delivery (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                provider TEXT NOT NULL,
                delivery_id TEXT,
                delivery_status TEXT DEFAULT 'Pending',
                driver_name TEXT,
                driver_phone TEXT,
                tracking_url TEXT,
                estimated_time TEXT,
                delivery_fee REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            )
        ''')

        # Reviews table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                rating INTEGER NOT NULL,
                review_text TEXT,
                food_id INTEGER,
                order_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (food_id) REFERENCES foods(id),
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            )
        ''')

        # Coupons table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS coupons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                discount_type TEXT DEFAULT 'percentage',
                discount_value REAL NOT NULL,
                min_order_amount REAL DEFAULT 0,
                max_discount REAL DEFAULT 0,
                usage_limit INTEGER DEFAULT 100,
                used_count INTEGER DEFAULT 0,
                valid_from DATE,
                valid_until DATE,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Admin users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')

        # Order history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                status TEXT NOT NULL,
                notes TEXT,
                updated_by TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            )
        ''')

        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                notification_type TEXT DEFAULT 'info',
                target TEXT DEFAULT 'all',
                is_read INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Favorites table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_phone TEXT NOT NULL,
                food_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (food_id) REFERENCES foods(id),
                UNIQUE(customer_phone, food_id)
            )
        ''')

        self.conn.commit()

    def _initialize_default_settings(self):
        """Initialize default business settings"""
        default_settings = {
            'business_name': 'Home Kitchen',
            'business_tagline': 'Delicious Home-Cooked Food Delivered to Your Door',
            'logo_path': 'assets/logo.png',
            'banner_path': 'assets/banner.jpg',
            'phone_number': '+91 9876543210',
            'whatsapp_number': '+919876543210',
            'instagram_link': 'https://instagram.com/homekitchen',
            'facebook_link': 'https://facebook.com/homekitchen',
            'upi_id': 'homekitchen@upi',
            'delivery_charges': '30',
            'free_delivery_above': '500',
            'gst_percentage': '5',
            'opening_time': '09:00',
            'closing_time': '22:00',
            'delivery_areas': 'Downtown,Westside,Northgate,Southcity,Eastend',
            'minimum_order_amount': '100',
            'estimated_delivery_time': '45',
            'business_address': '123, Food Street, City Center',
            'business_email': 'order@homekitchen.com',
            'about_business': 'We serve authentic home-cooked meals prepared with love and fresh ingredients.',
            'admin_username': 'admin',
            'admin_password': 'admin123',
            'theme_mode': 'light',
            'currency_symbol': '₹',
            'max_delivery_distance': '10',
            'service_charge': '0',
            'packing_charges': '0'
        }

        cursor = self.conn.cursor()
        for key, value in default_settings.items():
            cursor.execute('''
                INSERT OR IGNORE INTO settings (setting_key, setting_value)
                VALUES (?, ?)
            ''', (key, value))

        self.conn.commit()

        # Create default admin user
        self._create_default_admin()

    def _create_default_admin(self):
        """Create default admin user if not exists"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT id FROM admin_users WHERE username = ?", ('admin',))
        if not cursor.fetchone():
            password_hash = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            cursor.execute('''
                INSERT INTO admin_users (username, password_hash, email)
                VALUES (?, ?, ?)
            ''', ('admin', password_hash, 'admin@homekitchen.com'))
            self.conn.commit()

    # ==================== SETTINGS MANAGEMENT ====================

    def get_setting(self, key: str) -> Optional[str]:
        """Get a specific setting value"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT setting_value FROM settings WHERE setting_key = ?", (key,))
        result = cursor.fetchone()
        return result['setting_value'] if result else None

    def get_all_settings(self) -> Dict[str, str]:
        """Get all settings as dictionary"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT setting_key, setting_value FROM settings")
        return {row['setting_key']: row['setting_value'] for row in cursor.fetchall()}

    def update_setting(self, key: str, value: str) -> bool:
        """Update a specific setting"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE settings SET setting_value = ?, updated_at = CURRENT_TIMESTAMP
                WHERE setting_key = ?
            ''', (value, key))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def update_settings(self, settings: Dict[str, str]) -> bool:
        """Update multiple settings at once"""
        try:
            cursor = self.conn.cursor()
            for key, value in settings.items():
                cursor.execute('''
                    UPDATE settings SET setting_value = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE setting_key = ?
                ''', (value, key))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    # ==================== FOOD MANAGEMENT ====================

    def add_food(self, food_data: Dict[str, Any]) -> int:
        """Add a new food item"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO foods (name, description, price, offer_price, image_path,
                             category, food_type, availability, quantity_available,
                             preparation_time, rating, featured, today_special)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            food_data.get('name'),
            food_data.get('description', ''),
            food_data.get('price', 0),
            food_data.get('offer_price', 0),
            food_data.get('image_path', ''),
            food_data.get('category', 'Main Course'),
            food_data.get('food_type', 'Veg'),
            food_data.get('availability', 1),
            food_data.get('quantity_available', 100),
            food_data.get('preparation_time', 30),
            food_data.get('rating', 4.0),
            food_data.get('featured', 0),
            food_data.get('today_special', 0)
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_foods(self) -> List[Dict]:
        """Get all food items"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM foods ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]

    def get_food_by_id(self, food_id: int) -> Optional[Dict]:
        """Get a specific food item by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM foods WHERE id = ?", (food_id,))
        result = cursor.fetchone()
        return dict(result) if result else None

    def get_foods_by_category(self, category: str) -> List[Dict]:
        """Get foods by category"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM foods WHERE category = ? AND availability = 1", (category,))
        return [dict(row) for row in cursor.fetchall()]

    def get_foods_by_type(self, food_type: str) -> List[Dict]:
        """Get foods by type (Veg/Non Veg)"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM foods WHERE food_type = ? AND availability = 1", (food_type,))
        return [dict(row) for row in cursor.fetchall()]

    def get_featured_foods(self) -> List[Dict]:
        """Get featured food items"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM foods WHERE featured = 1 AND availability = 1")
        return [dict(row) for row in cursor.fetchall()]

    def get_today_special(self) -> List[Dict]:
        """Get today's special items"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM foods WHERE today_special = 1 AND availability = 1")
        return [dict(row) for row in cursor.fetchall()]

    def get_popular_foods(self, limit: int = 8) -> List[Dict]:
        """Get popular foods based on rating"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM foods WHERE availability = 1
            ORDER BY rating DESC, created_at DESC LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def update_food(self, food_id: int, food_data: Dict[str, Any]) -> bool:
        """Update a food item"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE foods SET
                    name = ?, description = ?, price = ?, offer_price = ?,
                    image_path = ?, category = ?, food_type = ?, availability = ?,
                    quantity_available = ?, preparation_time = ?, rating = ?,
                    featured = ?, today_special = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (
                food_data.get('name'),
                food_data.get('description', ''),
                food_data.get('price', 0),
                food_data.get('offer_price', 0),
                food_data.get('image_path', ''),
                food_data.get('category', 'Main Course'),
                food_data.get('food_type', 'Veg'),
                food_data.get('availability', 1),
                food_data.get('quantity_available', 100),
                food_data.get('preparation_time', 30),
                food_data.get('rating', 4.0),
                food_data.get('featured', 0),
                food_data.get('today_special', 0),
                food_id
            ))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def delete_food(self, food_id: int) -> bool:
        """Delete a food item"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM foods WHERE id = ?", (food_id,))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def search_foods(self, query: str) -> List[Dict]:
        """Search foods by name or description"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM foods WHERE availability = 1 AND
            (name LIKE ? OR description LIKE ? OR category LIKE ?)
        ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
        return [dict(row) for row in cursor.fetchall()]

    def get_categories(self) -> List[str]:
        """Get all unique categories"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM foods WHERE availability = 1")
        return [row['category'] for row in cursor.fetchall()]

    # ==================== CUSTOMER MANAGEMENT ====================

    def add_customer(self, customer_data: Dict[str, str]) -> int:
        """Add a new customer"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO customers (name, phone, email, address, landmark, pincode)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            customer_data.get('name', ''),
            customer_data.get('phone', ''),
            customer_data.get('email', ''),
            customer_data.get('address', ''),
            customer_data.get('landmark', ''),
            customer_data.get('pincode', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_customer_by_phone(self, phone: str) -> Optional[Dict]:
        """Get customer by phone number"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE phone = ?", (phone,))
        result = cursor.fetchone()
        return dict(result) if result else None

    def update_customer(self, customer_id: int, customer_data: Dict[str, str]) -> bool:
        """Update customer information"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE customers SET name = ?, email = ?, address = ?, landmark = ?, pincode = ?
                WHERE id = ?
            ''', (
                customer_data.get('name', ''),
                customer_data.get('email', ''),
                customer_data.get('address', ''),
                customer_data.get('landmark', ''),
                customer_data.get('pincode', ''),
                customer_id
            ))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def update_customer_last_order(self, customer_id: int) -> bool:
        """Update customer's last order timestamp"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE customers SET last_order_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (customer_id,))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_customer_order_history(self, customer_phone: str) -> List[Dict]:
        """Get order history for a customer"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM orders WHERE customer_phone = ?
            ORDER BY created_at DESC
        ''', (customer_phone,))
        return [dict(row) for row in cursor.fetchall()]

    # ==================== ORDER MANAGEMENT ====================

    def generate_order_id(self) -> str:
        """Generate unique order ID"""
        import random
        import string
        date_part = datetime.now().strftime('%Y%m%d')
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"ORD{date_part}{random_part}"

    def create_order(self, order_data: Dict[str, Any]) -> Tuple[str, int]:
        """Create a new order"""
        cursor = self.conn.cursor()
        order_id = self.generate_order_id()

        cursor.execute('''
            INSERT INTO orders (order_id, customer_id, customer_name, customer_phone,
                              delivery_address, landmark, pincode, delivery_instructions,
                              items_json, subtotal, gst, delivery_charges, discount,
                              grand_total, payment_method, payment_status, coupon_code,
                              estimated_delivery_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            order_id,
            order_data.get('customer_id'),
            order_data.get('customer_name', ''),
            order_data.get('customer_phone', ''),
            order_data.get('delivery_address', ''),
            order_data.get('landmark', ''),
            order_data.get('pincode', ''),
            order_data.get('delivery_instructions', ''),
            json.dumps(order_data.get('items', [])),
            order_data.get('subtotal', 0),
            order_data.get('gst', 0),
            order_data.get('delivery_charges', 0),
            order_data.get('discount', 0),
            order_data.get('grand_total', 0),
            order_data.get('payment_method', 'COD'),
            order_data.get('payment_status', 'Pending'),
            order_data.get('coupon_code', ''),
            order_data.get('estimated_delivery_time', '')
        ))
        self.conn.commit()

        # Add to order history
        self._add_order_history(order_id, 'Order Received', 'Order placed successfully')

        return order_id, cursor.lastrowid

    def _add_order_history(self, order_id: str, status: str, notes: str = ''):
        """Add entry to order history"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO order_history (order_id, status, notes)
            VALUES (?, ?, ?)
        ''', (order_id, status, notes))
        self.conn.commit()

    def get_order_by_id(self, order_id: str) -> Optional[Dict]:
        """Get order by order ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        result = cursor.fetchone()
        if result:
            order = dict(result)
            order['items'] = json.loads(order['items_json'])
            return order
        return None

    def get_all_orders(self, status_filter: str = None) -> List[Dict]:
        """Get all orders with optional status filter"""
        cursor = self.conn.cursor()
        if status_filter and status_filter != 'All':
            cursor.execute('''
                SELECT * FROM orders WHERE order_status = ?
                ORDER BY created_at DESC
            ''', (status_filter,))
        else:
            cursor.execute("SELECT * FROM orders ORDER BY created_at DESC")
        orders = []
        for row in cursor.fetchall():
            order = dict(row)
            order['items'] = json.loads(order['items_json'])
            orders.append(order)
        return orders

    def get_today_orders(self) -> List[Dict]:
        """Get today's orders"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM orders WHERE DATE(created_at) = DATE('now')
            ORDER BY created_at DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]

    def update_order_status(self, order_id: str, status: str, notes: str = '') -> bool:
        """Update order status"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE orders SET order_status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE order_id = ?
            ''', (status, order_id))
            self.conn.commit()
            self._add_order_history(order_id, status, notes)
            return True
        except sqlite3.Error:
            return False

    def update_payment_status(self, order_id: str, payment_status: str) -> bool:
        """Update payment status"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE orders SET payment_status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE order_id = ?
            ''', (payment_status, order_id))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def assign_delivery_partner(self, order_id: str, partner: str, delivery_id: str) -> bool:
        """Assign delivery partner to order"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE orders SET delivery_partner = ?, delivery_id = ?,
                order_status = 'Out for Delivery', updated_at = CURRENT_TIMESTAMP
                WHERE order_id = ?
            ''', (partner, delivery_id, order_id))
            self.conn.commit()
            self._add_order_history(order_id, 'Out for Delivery', f'Assigned to {partner}')
            return True
        except sqlite3.Error:
            return False

    def get_order_count_by_status(self, status: str) -> int:
        """Get count of orders by status"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM orders WHERE order_status = ?", (status,))
        return cursor.fetchone()[0]

    def get_revenue_data(self, date_filter: str = 'today') -> float:
        """Get revenue data based on date filter"""
        cursor = self.conn.cursor()
        if date_filter == 'today':
            cursor.execute('''
                SELECT SUM(grand_total) FROM orders
                WHERE DATE(created_at) = DATE('now') AND payment_status = 'Completed'
            ''')
        elif date_filter == 'week':
            cursor.execute('''
                SELECT SUM(grand_total) FROM orders
                WHERE DATE(created_at) >= DATE('now', '-7 days') AND payment_status = 'Completed'
            ''')
        elif date_filter == 'month':
            cursor.execute('''
                SELECT SUM(grand_total) FROM orders
                WHERE DATE(created_at) >= DATE('now', '-30 days') AND payment_status = 'Completed'
            ''')
        else:
            cursor.execute('''
                SELECT SUM(grand_total) FROM orders WHERE payment_status = 'Completed'
            ''')
        result = cursor.fetchone()[0]
        return result if result else 0

    # ==================== PAYMENT MANAGEMENT ====================

    def create_payment(self, payment_data: Dict[str, Any]) -> int:
        """Create a payment record"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO payments (order_id, payment_method, amount, transaction_id,
                                payment_status, qr_code_path, upi_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            payment_data.get('order_id', ''),
            payment_data.get('payment_method', ''),
            payment_data.get('amount', 0),
            payment_data.get('transaction_id', ''),
            payment_data.get('payment_status', 'Pending'),
            payment_data.get('qr_code_path', ''),
            payment_data.get('upi_id', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def update_payment(self, order_id: str, payment_data: Dict[str, Any]) -> bool:
        """Update payment record"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE payments SET transaction_id = ?, payment_status = ?,
                updated_at = CURRENT_TIMESTAMP
                WHERE order_id = ?
            ''', (
                payment_data.get('transaction_id', ''),
                payment_data.get('payment_status', 'Pending'),
                order_id
            ))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_payment_by_order(self, order_id: str) -> Optional[Dict]:
        """Get payment by order ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM payments WHERE order_id = ?", (order_id,))
        result = cursor.fetchone()
        return dict(result) if result else None

    # ==================== COUPON MANAGEMENT ====================

    def get_coupon_by_code(self, code: str) -> Optional[Dict]:
        """Get coupon by code"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM coupons WHERE code = ? AND is_active = 1
            AND (valid_until IS NULL OR valid_until >= DATE('now'))
            AND (usage_limit = 0 OR used_count < usage_limit)
        ''', (code,))
        result = cursor.fetchone()
        return dict(result) if result else None

    def use_coupon(self, code: str) -> bool:
        """Increment coupon usage count"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE coupons SET used_count = used_count + 1
                WHERE code = ?
            ''', (code,))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def add_coupon(self, coupon_data: Dict[str, Any]) -> int:
        """Add a new coupon"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO coupons (code, discount_type, discount_value, min_order_amount,
                                max_discount, usage_limit, valid_from, valid_until, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            coupon_data.get('code', ''),
            coupon_data.get('discount_type', 'percentage'),
            coupon_data.get('discount_value', 0),
            coupon_data.get('min_order_amount', 0),
            coupon_data.get('max_discount', 0),
            coupon_data.get('usage_limit', 100),
            coupon_data.get('valid_from'),
            coupon_data.get('valid_until'),
            coupon_data.get('is_active', 1)
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_coupons(self) -> List[Dict]:
        """Get all coupons"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM coupons ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]

    # ==================== REVIEW MANAGEMENT ====================

    def add_review(self, review_data: Dict[str, Any]) -> int:
        """Add a customer review"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO reviews (customer_name, customer_phone, rating, review_text, food_id, order_id)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            review_data.get('customer_name', ''),
            review_data.get('customer_phone', ''),
            review_data.get('rating', 5),
            review_data.get('review_text', ''),
            review_data.get('food_id'),
            review_data.get('order_id', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_recent_reviews(self, limit: int = 10) -> List[Dict]:
        """Get recent reviews"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM reviews ORDER BY created_at DESC LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_reviews_for_food(self, food_id: int) -> List[Dict]:
        """Get reviews for a specific food"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM reviews WHERE food_id = ? ORDER BY created_at DESC
        ''', (food_id,))
        return [dict(row) for row in cursor.fetchall()]

    # ==================== DELIVERY MANAGEMENT ====================

    def create_delivery_record(self, delivery_data: Dict[str, Any]) -> int:
        """Create delivery record"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO delivery (order_id, provider, delivery_id, delivery_status,
                                driver_name, driver_phone, tracking_url, estimated_time, delivery_fee)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            delivery_data.get('order_id', ''),
            delivery_data.get('provider', ''),
            delivery_data.get('delivery_id', ''),
            delivery_data.get('delivery_status', 'Pending'),
            delivery_data.get('driver_name', ''),
            delivery_data.get('driver_phone', ''),
            delivery_data.get('tracking_url', ''),
            delivery_data.get('estimated_time', ''),
            delivery_data.get('delivery_fee', 0)
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_delivery_by_order(self, order_id: str) -> Optional[Dict]:
        """Get delivery by order ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM delivery WHERE order_id = ?", (order_id,))
        result = cursor.fetchone()
        return dict(result) if result else None

    # ==================== FAVORITES MANAGEMENT ====================

    def add_to_favorites(self, customer_phone: str, food_id: int) -> bool:
        """Add food to customer favorites"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO favorites (customer_phone, food_id)
                VALUES (?, ?)
            ''', (customer_phone, food_id))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def remove_from_favorites(self, customer_phone: str, food_id: int) -> bool:
        """Remove food from favorites"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                DELETE FROM favorites WHERE customer_phone = ? AND food_id = ?
            ''', (customer_phone, food_id))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_favorites(self, customer_phone: str) -> List[Dict]:
        """Get customer's favorite foods"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT f.* FROM foods f
            JOIN favorites fav ON f.id = fav.food_id
            WHERE fav.customer_phone = ?
        ''', (customer_phone,))
        return [dict(row) for row in cursor.fetchall()]

    def is_favorite(self, customer_phone: str, food_id: int) -> bool:
        """Check if food is in favorites"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id FROM favorites WHERE customer_phone = ? AND food_id = ?
        ''', (customer_phone, food_id))
        return cursor.fetchone() is not None

    # ==================== NOTIFICATION MANAGEMENT ====================

    def add_notification(self, title: str, message: str, notification_type: str = 'info',
                        target: str = 'all') -> int:
        """Add a notification"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO notifications (title, message, notification_type, target)
            VALUES (?, ?, ?, ?)
        ''', (title, message, notification_type, target))
        self.conn.commit()
        return cursor.lastrowid

    def get_unread_notifications(self, target: str = 'all') -> List[Dict]:
        """Get unread notifications"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM notifications WHERE is_read = 0
            AND (target = ? OR target = 'all')
            ORDER BY created_at DESC
        ''', (target,))
        return [dict(row) for row in cursor.fetchall()]

    def mark_notification_read(self, notification_id: int) -> bool:
        """Mark notification as read"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE notifications SET is_read = 1 WHERE id = ?
            ''', (notification_id,))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    # ==================== ADMIN AUTHENTICATION ====================

    def verify_admin(self, username: str, password: str) -> bool:
        """Verify admin credentials"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT password_hash FROM admin_users WHERE username = ?", (username,))
        result = cursor.fetchone()
        if result:
            try:
                return bcrypt.checkpw(password.encode('utf-8'),
                                      result['password_hash'].encode('utf-8'))
            except Exception:
                return False
        return False

    def update_admin_password(self, username: str, new_password: str) -> bool:
        """Update admin password"""
        try:
            password_hash = bcrypt.hashpw(new_password.encode('utf-8'),
                                          bcrypt.gensalt()).decode('utf-8')
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE admin_users SET password_hash = ? WHERE username = ?
            ''', (password_hash, username))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def update_admin_last_login(self, username: str) -> bool:
        """Update admin last login timestamp"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE admin_users SET last_login = CURRENT_TIMESTAMP WHERE username = ?
            ''', (username,))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    # ==================== DASHBOARD STATISTICS ====================

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics"""
        cursor = self.conn.cursor()

        stats = {}

        # Today's orders
        cursor.execute('''
            SELECT COUNT(*) FROM orders WHERE DATE(created_at) = DATE('now')
        ''')
        stats['today_orders'] = cursor.fetchone()[0]

        # Today's revenue
        cursor.execute('''
            SELECT SUM(grand_total) FROM orders
            WHERE DATE(created_at) = DATE('now') AND payment_status = 'Completed'
        ''')
        stats['today_revenue'] = cursor.fetchone()[0] or 0

        # Pending orders
        cursor.execute('''
            SELECT COUNT(*) FROM orders WHERE order_status IN
            ('Order Received', 'Preparing', 'Ready')
        ''')
        stats['pending_orders'] = cursor.fetchone()[0]

        # Completed orders today
        cursor.execute('''
            SELECT COUNT(*) FROM orders WHERE DATE(created_at) = DATE('now')
            AND order_status = 'Delivered'
        ''')
        stats['completed_today'] = cursor.fetchone()[0]

        # Total customers
        cursor.execute("SELECT COUNT(*) FROM customers")
        stats['total_customers'] = cursor.fetchone()[0]

        # Total foods
        cursor.execute("SELECT COUNT(*) FROM foods WHERE availability = 1")
        stats['total_foods'] = cursor.fetchone()[0]

        # Monthly revenue
        cursor.execute('''
            SELECT SUM(grand_total) FROM orders
            WHERE DATE(created_at) >= DATE('now', '-30 days') AND payment_status = 'Completed'
        ''')
        stats['monthly_revenue'] = cursor.fetchone()[0] or 0

        return stats

    def get_popular_items_stats(self, limit: int = 5) -> List[Dict]:
        """Get popular items based on order frequency"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT f.name, f.price, f.rating, COUNT(*) as order_count
            FROM foods f
            JOIN orders o ON o.items_json LIKE '%' || f.name || '%'
            WHERE o.payment_status = 'Completed'
            GROUP BY f.id
            ORDER BY order_count DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_recent_orders(self, limit: int = 10) -> List[Dict]:
        """Get recent orders for dashboard"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT order_id, customer_name, grand_total, payment_status,
                   order_status, created_at
            FROM orders ORDER BY created_at DESC LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]

    # ==================== CLEANUP ====================

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __del__(self):
        """Destructor - close connection"""
        self.close()


# Database instance
db = Database()
