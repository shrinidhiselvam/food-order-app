"""
Sample Data Script for Home Food Ordering Application
Populates the database with sample foods, coupons, and settings for demonstration.
Run this script once to initialize demo data.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import Database


def add_sample_foods(db: Database):
    """Add sample food items"""
    foods = [
        # Breakfast
        {
            'name': 'Masala Dosa',
            'description': 'Crispy rice crepe served with sambar and chutneys',
            'price': 120,
            'offer_price': 99,
            'category': 'Breakfast',
            'food_type': 'Veg',
            'rating': 4.8,
            'preparation_time': 20,
            'featured': 1,
            'today_special': 1
        },
        {
            'name': 'Idli Sambar',
            'description': 'Soft steamed rice cakes with vegetable sambar',
            'price': 80,
            'offer_price': 0,
            'category': 'Breakfast',
            'food_type': 'Veg',
            'rating': 4.6,
            'preparation_time': 15,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Poha',
            'description': 'Flattened rice with peanuts and spices',
            'price': 60,
            'offer_price': 0,
            'category': 'Breakfast',
            'food_type': 'Veg',
            'rating': 4.5,
            'preparation_time': 15,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Aloo Paratha',
            'description': 'Whole wheat bread stuffed with spiced potato',
            'price': 90,
            'offer_price': 75,
            'category': 'Breakfast',
            'food_type': 'Veg',
            'rating': 4.7,
            'preparation_time': 25,
            'featured': 1,
            'today_special': 0
        },
        # Lunch/Dinner Main Course
        {
            'name': 'Butter Chicken',
            'description': 'Tender chicken in rich tomato-based creamy gravy',
            'price': 280,
            'offer_price': 240,
            'category': 'Main Course',
            'food_type': 'Non Veg',
            'rating': 4.9,
            'preparation_time': 35,
            'featured': 1,
            'today_special': 1
        },
        {
            'name': 'Paneer Butter Masala',
            'description': 'Cottage cheese cubes in rich tomato gravy',
            'price': 220,
            'offer_price': 0,
            'category': 'Main Course',
            'food_type': 'Veg',
            'rating': 4.8,
            'preparation_time': 30,
            'featured': 1,
            'today_special': 0
        },
        {
            'name': 'Dal Makhani',
            'description': 'Black lentils slow-cooked overnight with butter',
            'price': 180,
            'offer_price': 150,
            'category': 'Main Course',
            'food_type': 'Veg',
            'rating': 4.7,
            'preparation_time': 25,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Chicken Biryani',
            'description': 'Fragrant basmati rice layered with spiced chicken',
            'price': 320,
            'offer_price': 280,
            'category': 'Main Course',
            'food_type': 'Non Veg',
            'rating': 4.9,
            'preparation_time': 45,
            'featured': 1,
            'today_special': 1
        },
        {
            'name': 'Veg Biryani',
            'description': 'Fragrant rice with mixed vegetables and spices',
            'price': 200,
            'offer_price': 0,
            'category': 'Main Course',
            'food_type': 'Veg',
            'rating': 4.6,
            'preparation_time': 40,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Palak Paneer',
            'description': 'Cottage cheese in creamy spinach gravy',
            'price': 200,
            'offer_price': 0,
            'category': 'Main Course',
            'food_type': 'Veg',
            'rating': 4.7,
            'preparation_time': 30,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Mutton Rogan Josh',
            'description': 'Tender mutton in aromatic Kashmiri gravy',
            'price': 380,
            'offer_price': 320,
            'category': 'Main Course',
            'food_type': 'Non Veg',
            'rating': 4.8,
            'preparation_time': 50,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Fish Curry',
            'description': 'Fresh fish in tangy coconut curry',
            'price': 300,
            'offer_price': 0,
            'category': 'Main Course',
            'food_type': 'Non Veg',
            'rating': 4.7,
            'preparation_time': 35,
            'featured': 0,
            'today_special': 0
        },
        # Starters/Snacks
        {
            'name': 'Samosa',
            'description': 'Crispy pastry with spiced potato filling',
            'price': 30,
            'offer_price': 0,
            'category': 'Snacks',
            'food_type': 'Veg',
            'rating': 4.5,
            'preparation_time': 15,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Chicken Tikka',
            'description': 'Marinated chicken grilled in tandoor',
            'price': 180,
            'offer_price': 0,
            'category': 'Starters',
            'food_type': 'Non Veg',
            'rating': 4.8,
            'preparation_time': 30,
            'featured': 1,
            'today_special': 0
        },
        {
            'name': 'Paneer Tikka',
            'description': 'Marinated cottage cheese grilled to perfection',
            'price': 150,
            'offer_price': 120,
            'category': 'Starters',
            'food_type': 'Veg',
            'rating': 4.7,
            'preparation_time': 25,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Veg Spring Rolls',
            'description': 'Crispy rolls stuffed with vegetables',
            'price': 100,
            'offer_price': 0,
            'category': 'Snacks',
            'food_type': 'Veg',
            'rating': 4.4,
            'preparation_time': 20,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Pakora Platter',
            'description': 'Assorted vegetable fritters with chutney',
            'price': 80,
            'offer_price': 0,
            'category': 'Snacks',
            'food_type': 'Veg',
            'rating': 4.3,
            'preparation_time': 15,
            'featured': 0,
            'today_special': 0
        },
        # Desserts
        {
            'name': 'Gulab Jamun',
            'description': 'Deep-fried milk dumplings in sugar syrup',
            'price': 60,
            'offer_price': 0,
            'category': 'Dessert',
            'food_type': 'Veg',
            'rating': 4.6,
            'preparation_time': 10,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Rasmalai',
            'description': 'Soft paneer discs in sweetened milk',
            'price': 80,
            'offer_price': 70,
            'category': 'Dessert',
            'food_type': 'Veg',
            'rating': 4.8,
            'preparation_time': 10,
            'featured': 1,
            'today_special': 0
        },
        {
            'name': 'Kheer',
            'description': 'Traditional rice pudding with nuts',
            'price': 70,
            'offer_price': 0,
            'category': 'Dessert',
            'food_type': 'Veg',
            'rating': 4.5,
            'preparation_time': 15,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Ice Cream Sundae',
            'description': 'Vanilla ice cream with chocolate sauce and nuts',
            'price': 100,
            'offer_price': 0,
            'category': 'Dessert',
            'food_type': 'Veg',
            'rating': 4.7,
            'preparation_time': 5,
            'featured': 0,
            'today_special': 0
        },
        # Beverages
        {
            'name': 'Masala Chai',
            'description': 'Spiced Indian tea with milk',
            'price': 30,
            'offer_price': 0,
            'category': 'Beverages',
            'food_type': 'Veg',
            'rating': 4.6,
            'preparation_time': 5,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Lassi',
            'description': 'Yogurt-based drink - sweet or salted',
            'price': 50,
            'offer_price': 40,
            'category': 'Beverages',
            'food_type': 'Veg',
            'rating': 4.5,
            'preparation_time': 5,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Fresh Lime Soda',
            'description': 'Refreshing lime drink - sweet or salted',
            'price': 40,
            'offer_price': 0,
            'category': 'Beverages',
            'food_type': 'Veg',
            'rating': 4.4,
            'preparation_time': 5,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Mango Shake',
            'description': 'Creamy mango milkshake',
            'price': 80,
            'offer_price': 0,
            'category': 'Beverages',
            'food_type': 'Veg',
            'rating': 4.7,
            'preparation_time': 10,
            'featured': 0,
            'today_special': 0
        },
        # Breads
        {
            'name': 'Butter Naan',
            'description': 'Soft leavened bread with butter',
            'price': 40,
            'offer_price': 0,
            'category': 'Sides',
            'food_type': 'Veg',
            'rating': 4.5,
            'preparation_time': 10,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Tandoori Roti',
            'description': 'Whole wheat bread cooked in tandoor',
            'price': 25,
            'offer_price': 0,
            'category': 'Sides',
            'food_type': 'Veg',
            'rating': 4.3,
            'preparation_time': 10,
            'featured': 0,
            'today_special': 0
        },
        {
            'name': 'Jeera Rice',
            'description': 'Basmati rice tempered with cumin',
            'price': 100,
            'offer_price': 0,
            'category': 'Sides',
            'food_type': 'Veg',
            'rating': 4.4,
            'preparation_time': 20,
            'featured': 0,
            'today_special': 0
        }
    ]

    added_count = 0
    for food in foods:
        try:
            db.add_food(food)
            added_count += 1
        except Exception as e:
            print(f"Error adding {food['name']}: {e}")

    print(f"Added {added_count} food items")


def add_sample_coupons(db: Database):
    """Add sample coupons"""
    coupons = [
        {
            'code': 'WELCOME10',
            'discount_type': 'percentage',
            'discount_value': 10,
            'min_order_amount': 200,
            'max_discount': 50,
            'usage_limit': 100,
            'is_active': 1
        },
        {
            'code': 'SAVE50',
            'discount_type': 'fixed',
            'discount_value': 50,
            'min_order_amount': 300,
            'max_discount': 0,
            'usage_limit': 50,
            'is_active': 1
        },
        {
            'code': 'FIRSTORDER',
            'discount_type': 'percentage',
            'discount_value': 15,
            'min_order_amount': 150,
            'max_discount': 100,
            'usage_limit': 200,
            'is_active': 1
        },
        {
            'code': 'WEEKEND20',
            'discount_type': 'percentage',
            'discount_value': 20,
            'min_order_amount': 500,
            'max_discount': 150,
            'usage_limit': 30,
            'is_active': 1
        }
    ]

    added_count = 0
    for coupon in coupons:
        try:
            db.add_coupon(coupon)
            added_count += 1
        except Exception as e:
            print(f"Error adding coupon {coupon['code']}: {e}")

    print(f"Added {added_count} coupons")


def add_sample_reviews(db: Database):
    """Add sample customer reviews"""
    reviews = [
        {
            'customer_name': 'Rahul Sharma',
            'customer_phone': '9876543210',
            'rating': 5,
            'review_text': 'Amazing food! The butter chicken was absolutely delicious. Will order again!'
        },
        {
            'customer_name': 'Priya Patel',
            'customer_phone': '9876543211',
            'rating': 5,
            'review_text': 'Best home-cooked meal delivery in town. Very authentic taste!'
        },
        {
            'customer_name': 'Amit Kumar',
            'customer_phone': '9876543212',
            'rating': 4,
            'review_text': 'Great quality and quick delivery. Highly recommended!'
        },
        {
            'customer_name': 'Sneha Reddy',
            'customer_phone': '9876543213',
            'rating': 5,
            'review_text': 'The biryani was perfect! Just like my mom makes it.'
        },
        {
            'customer_name': 'Vikram Singh',
            'customer_phone': '9876543214',
            'rating': 4,
            'review_text': 'Good portion sizes and reasonable prices. Will try more dishes.'
        },
        {
            'customer_name': 'Meera Joshi',
            'customer_phone': '9876543215',
            'rating': 5,
            'review_text': 'Finally found authentic home food! Love the menu variety.'
        }
    ]

    added_count = 0
    for review in reviews:
        try:
            db.add_review(review)
            added_count += 1
        except Exception as e:
            print(f"Error adding review: {e}")

    print(f"Added {added_count} reviews")


def update_settings(db: Database):
    """Update business settings with sample data"""
    settings = {
        'business_name': 'Home Kitchen',
        'business_tagline': 'Delicious Home-Cooked Food Delivered to Your Door',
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
        'delivery_areas': 'Downtown,Westside,Northgate,Southcity,Eastend,Central',
        'minimum_order_amount': '100',
        'estimated_delivery_time': '45',
        'business_address': '123, Food Street, City Center, Metro City - 400001',
        'business_email': 'order@homekitchen.com',
        'about_business': 'We serve authentic home-cooked meals prepared with love and fresh ingredients. Our recipes have been passed down through generations, bringing you the taste of traditional Indian home cooking.',
    }

    db.update_settings(settings)
    print("Updated business settings")


def main():
    """Main function to populate sample data"""
    print("Initializing sample data...")
    print("-" * 50)

    # Initialize database
    db = Database()

    # Add sample data
    add_sample_foods(db)
    add_sample_coupons(db)
    add_sample_reviews(db)
    update_settings(db)

    print("-" * 50)
    print("Sample data initialized successfully!")
    print("\nYou can now run the Streamlit app:")
    print("  cd HomeFoodApp && streamlit run app.py")
    print("\nAdmin Login: admin / admin123")
    print("\nSample Coupons:")
    print("  - WELCOME10 (10% off, min order 200)")
    print("  - SAVE50 (Rs.50 off, min order 300)")
    print("  - FIRSTORDER (15% off, min order 150)")
    print("  - WEEKEND20 (20% off, min order 500)")


if __name__ == "__main__":
    main()
