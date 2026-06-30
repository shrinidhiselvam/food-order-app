"""
Utility Module for Home Food Ordering Application
Contains helper functions, CSS styles, icons, and common utilities.
"""

import streamlit as st
from PIL import Image
import os
import io
import base64
import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import random
import string


# ==================== CSS STYLES ====================

def load_css():
    """Load custom CSS styles"""
    st.markdown("""
    <style>
        /* Import Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

        /* Global Styles */
        * {
            font-family: 'Poppins', sans-serif;
        }

        .main {
            background-color: #f8f9fa;
        }

        /* Light Mode CSS Variables */
        :root {
            --primary-color: #ff6b35;
            --primary-dark: #e55a2b;
            --secondary-color: #2d3436;
            --accent-color: #00b894;
            --background-color: #f8f9fa;
            --card-bg: #ffffff;
            --text-color: #2d3436;
            --text-muted: #636e72;
            --border-color: #dfe6e9;
            --success-color: #00b894;
            --warning-color: #fdcb6e;
            --error-color: #d63031;
            --veg-color: #00b894;
            --nonveg-color: #d63031;
            --shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
            --shadow-hover: 0 8px 25px rgba(0, 0, 0, 0.1);
            --border-radius: 16px;
            --transition: all 0.3s ease;
        }

        /* Dark Mode CSS Variables */
        .dark-mode {
            --primary-color: #ff6b35;
            --primary-dark: #e55a2b;
            --secondary-color: #dfe6e9;
            --accent-color: #00b894;
            --background-color: #1a1a2e;
            --card-bg: #16213e;
            --text-color: #f8f9fa;
            --text-muted: #b2bec3;
            --border-color: #2d3436;
            --shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
            --shadow-hover: 0 8px 25px rgba(0, 0, 0, 0.4);
        }

        /* Main content area */
        section.main > div {
            padding-top: 1rem;
        }

        /* Remove streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}

        /* Custom Title */
        .custom-title {
            font-size: 2.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, #ff6b35, #e55a2b);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 1rem;
        }

        /* Cards */
        .card {
            background: var(--card-bg);
            border-radius: var(--border-radius);
            box-shadow: var(--shadow);
            padding: 1.5rem;
            transition: var(--transition);
            border: 1px solid var(--border-color);
        }

        .card:hover {
            box-shadow: var(--shadow-hover);
            transform: translateY(-3px);
        }

        /* Food Card */
        .food-card {
            background: var(--card-bg);
            border-radius: var(--border-radius);
            overflow: hidden;
            box-shadow: var(--shadow);
            transition: var(--transition);
            border: 1px solid var(--border-color);
            height: 100%;
        }

        .food-card:hover {
            box-shadow: var(--shadow-hover);
            transform: translateY(-5px);
        }

        .food-card img {
            width: 100%;
            height: 180px;
            object-fit: cover;
            transition: transform 0.3s ease;
        }

        .food-card:hover img {
            transform: scale(1.05);
        }

        .food-card-body {
            padding: 1.25rem;
        }

        .food-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: var(--text-color);
            margin-bottom: 0.5rem;
        }

        .food-description {
            font-size: 0.85rem;
            color: var(--text-muted);
            margin-bottom: 0.75rem;
            line-height: 1.4;
        }

        .food-price {
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--primary-color);
        }

        .food-original-price {
            text-decoration: line-through;
            color: var(--text-muted);
            font-size: 0.9rem;
            margin-left: 0.5rem;
        }

        /* Badge Styles */
        .badge {
            display: inline-flex;
            align-items: center;
            padding: 0.25rem 0.75rem;
            border-radius: 50px;
            font-size: 0.75rem;
            font-weight: 500;
        }

        .badge-veg {
            background-color: rgba(0, 184, 148, 0.15);
            color: var(--veg-color);
            border: 1px solid var(--veg-color);
        }

        .badge-nonveg {
            background-color: rgba(214, 48, 49, 0.15);
            color: var(--nonveg-color);
            border: 1px solid var(--nonveg-color);
        }

        .badge-special {
            background: linear-gradient(135deg, #ff6b35, #e55a2b);
            color: white;
            border: none;
        }

        .badge-category {
            background-color: rgba(255, 107, 53, 0.1);
            color: var(--primary-color);
        }

        /* Rating Stars */
        .rating {
            color: #ffc107;
            font-size: 0.9rem;
        }

        .rating-value {
            color: var(--text-muted);
            font-size: 0.85rem;
            margin-left: 0.25rem;
        }

        /* Buttons */
        .stButton button {
            border-radius: 12px;
            font-weight: 500;
            transition: var(--transition);
            border: none;
            padding: 0.75rem 1.5rem;
        }

        .stButton button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(255, 107, 53, 0.4);
        }

        .primary-btn button {
            background: linear-gradient(135deg, #ff6b35, #e55a2b);
            color: white;
        }

        .secondary-btn button {
            background: var(--card-bg);
            color: var(--text-color);
            border: 1px solid var(--border-color);
        }

        /* Quantity Buttons */
        .quantity-btn button {
            width: 40px;
            height: 40px;
            border-radius: 10px;
            font-size: 1.2rem;
            padding: 0;
        }

        /* Input Fields */
        .stTextInput input, .stNumberInput input, .stTextArea textarea {
            border-radius: 12px;
            border: 1px solid var(--border-color);
            transition: var(--transition);
        }

        .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
            border-color: var(--primary-color);
            box-shadow: 0 0 0 3px rgba(255, 107, 53, 0.15);
        }

        /* Select Box */
        .stSelectbox > div > div {
            border-radius: 12px;
            border: 1px solid var(--border-color);
        }

        /* Sidebar */
        section[data-testid='stSidebar'] {
            background: var(--card-bg);
            border-right: 1px solid var(--border-color);
        }

        section[data-testid='stSidebar'] .element-container {
            margin-bottom: 1rem;
        }

        /* Navigation */
        .nav-link {
            display: flex;
            align-items: center;
            padding: 0.75rem 1rem;
            border-radius: 10px;
            color: var(--text-color);
            text-decoration: none;
            transition: var(--transition);
            margin-bottom: 0.5rem;
        }

        .nav-link:hover {
            background: rgba(255, 107, 53, 0.1);
            color: var(--primary-color);
        }

        .nav-link.active {
            background: linear-gradient(135deg, #ff6b35, #e55a2b);
            color: white;
        }

        /* Cart Item */
        .cart-item {
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 1rem;
            border: 1px solid var(--border-color);
        }

        /* Order Status */
        .status-badge {
            padding: 0.5rem 1rem;
            border-radius: 50px;
            font-weight: 500;
            font-size: 0.85rem;
        }

        .status-received {
            background: rgba(116, 185, 255, 0.15);
            color: #0984e3;
        }

        .status-preparing {
            background: rgba(253, 203, 110, 0.15);
            color: #e17055;
        }

        .status-ready {
            background: rgba(116, 185, 255, 0.15);
            color: #74b9ff;
        }

        .status-delivery {
            background: rgba(178, 190, 195, 0.15);
            color: #0984e3;
        }

        .status-delivered {
            background: rgba(0, 184, 148, 0.15);
            color: #00b894;
        }

        /* Hero Section */
        .hero-section {
            background: linear-gradient(135deg, #ff6b35 0%, #e55a2b 100%);
            padding: 3rem 2rem;
            border-radius: var(--border-radius);
            margin-bottom: 2rem;
            color: white;
            position: relative;
            overflow: hidden;
        }

        .hero-section::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -20%;
            width: 60%;
            height: 200%;
            background: rgba(255, 255, 255, 0.1);
            transform: rotate(30deg);
        }

        .hero-title {
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
        }

        .hero-subtitle {
            font-size: 1.1rem;
            opacity: 0.9;
        }

        /* Stats Cards */
        .stat-card {
            background: var(--card-bg);
            border-radius: var(--border-radius);
            padding: 1.5rem;
            text-align: center;
            border: 1px solid var(--border-color);
            transition: var(--transition);
        }

        .stat-card:hover {
            transform: translateY(-3px);
            box-shadow: var(--shadow-hover);
        }

        .stat-card i {
            font-size: 2rem;
            margin-bottom: 0.5rem;
            color: var(--primary-color);
        }

        .stat-value {
            font-size: 2rem;
            font-weight: 700;
            color: var(--text-color);
        }

        .stat-label {
            font-size: 0.9rem;
            color: var(--text-muted);
        }

        /* Review Card */
        .review-card {
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1.25rem;
            border: 1px solid var(--border-color);
            margin-bottom: 1rem;
        }

        .review-author {
            font-weight: 600;
            color: var(--text-color);
        }

        .review-text {
            color: var(--text-muted);
            font-size: 0.9rem;
            margin-top: 0.5rem;
        }

        /* Success/Error Messages */
        .success-message {
            background: rgba(0, 184, 148, 0.15);
            border-left: 4px solid #00b894;
            padding: 1rem;
            border-radius: 0 12px 12px 0;
            margin: 1rem 0;
        }

        .error-message {
            background: rgba(214, 48, 49, 0.15);
            border-left: 4px solid #d63031;
            padding: 1rem;
            border-radius: 0 12px 12px 0;
            margin: 1rem 0;
        }

        .warning-message {
            background: rgba(253, 203, 110, 0.15);
            border-left: 4px solid #fdcb6e;
            padding: 1rem;
            border-radius: 0 12px 12px 0;
            margin: 1rem 0;
        }

        /* QR Code Container */
        .qr-container {
            text-align: center;
            padding: 2rem;
            background: var(--card-bg);
            border-radius: var(--border-radius);
            border: 2px dashed var(--border-color);
        }

        /* Footer */
        .footer {
            text-align: center;
            padding: 2rem;
            background: var(--card-bg);
            border-top: 1px solid var(--border-color);
            margin-top: 2rem;
        }

        /* Animations */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes slideIn {
            from { opacity: 0; transform: translateX(-20px); }
            to { opacity: 1; transform: translateX(0); }
        }

        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }

        .animate-fade-in {
            animation: fadeIn 0.5s ease-out;
        }

        .animate-slide-in {
            animation: slideIn 0.5s ease-out;
        }

        .animate-pulse {
            animation: pulse 2s infinite;
        }

        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }

        ::-webkit-scrollbar-track {
            background: var(--background-color);
        }

        ::-webkit-scrollbar-thumb {
            background: var(--primary-color);
            border-radius: 4px;
        }

        /* DataTable Header */
        .stDataFrame th {
            background: linear-gradient(135deg, #ff6b35, #e55a2b) !important;
            color: white !important;
        }

        /* Expander */
        .streamlit-expanderHeader {
            background: var(--card-bg);
            border-radius: 12px;
            border: 1px solid var(--border-color);
        }

        /* Social Icons */
        .social-icon {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 45px;
            height: 45px;
            border-radius: 50%;
            background: var(--primary-color);
            color: white;
            transition: var(--transition);
            margin: 0 0.5rem;
        }

        .social-icon:hover {
            transform: translateY(-3px);
            box-shadow: var(--shadow-hover);
        }

        /* Timer */
        .timer {
            font-size: 1.5rem;
            font-weight: 600;
            color: var(--primary-color);
        }

        /* Availability Badge */
        .availability-high {
            background: rgba(0, 184, 148, 0.15);
            color: #00b894;
        }

        .availability-low {
            background: rgba(253, 203, 110, 0.15);
            color: #e17055;
        }

        .availability-out {
            background: rgba(214, 48, 49, 0.15);
            color: #d63031;
        }

        /* Order Timeline */
        .timeline {
            position: relative;
            padding-left: 30px;
        }

        .timeline-item {
            position: relative;
            padding-bottom: 1.5rem;
        }

        .timeline-item::before {
            content: '';
            position: absolute;
            left: -25px;
            top: 5px;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: var(--border-color);
        }

        .timeline-item.active::before {
            background: var(--primary-color);
        }

        .timeline-item::after {
            content: '';
            position: absolute;
            left: -21px;
            top: 20px;
            width: 2px;
            height: calc(100% - 10px);
            background: var(--border-color);
        }

        .timeline-item:last-child::after {
            display: none;
        }

        /* Modal */
        .modal-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 9999;
        }

        .modal-content {
            background: var(--card-bg);
            border-radius: var(--border-radius);
            padding: 2rem;
            max-width: 500px;
            width: 90%;
            animation: fadeIn 0.3s ease-out;
        }

        /* Toast Notification */
        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            padding: 1rem 1.5rem;
            border-radius: 12px;
            background: var(--card-bg);
            box-shadow: var(--shadow-hover);
            border-left: 4px solid var(--primary-color);
            animation: slideIn 0.3s ease-out;
            z-index: 9999;
        }

        /* Dividers */
        hr {
            border: none;
            height: 1px;
            background: var(--border-color);
            margin: 1.5rem 0;
        }

        /* Loading Spinner */
        .spinner {
            display: inline-block;
            width: 40px;
            height: 40px;
            border: 3px solid var(--border-color);
            border-top-color: var(--primary-color);
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        /* Categories Grid */
        .category-card {
            text-align: center;
            padding: 1.5rem;
            background: var(--card-bg);
            border-radius: var(--border-radius);
            cursor: pointer;
            transition: var(--transition);
            border: 2px solid transparent;
        }

        .category-card:hover {
            border-color: var(--primary-color);
            transform: translateY(-5px);
        }

        .category-card i {
            font-size: 2.5rem;
            color: var(--primary-color);
            margin-bottom: 0.75rem;
        }

        /* Search Box */
        .search-box {
            position: relative;
        }

        .search-box input {
            padding-left: 45px;
        }

        .search-box i {
            position: absolute;
            left: 15px;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
        }

        /* Admin Dashboard Styles */
        .admin-stats {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1rem;
            margin-bottom: 2rem;
        }

        @media (max-width: 768px) {
            .admin-stats {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        /* Table Styles */
        .data-table {
            width: 100%;
            border-collapse: collapse;
        }

        .data-table th {
            background: var(--primary-color);
            color: white;
            padding: 1rem;
            text-align: left;
        }

        .data-table td {
            padding: 1rem;
            border-bottom: 1px solid var(--border-color);
        }

        .data-table tr:hover {
            background: rgba(255, 107, 53, 0.05);
        }

        /* Image Upload Area */
        .upload-area {
            border: 2px dashed var(--border-color);
            border-radius: var(--border-radius);
            padding: 2rem;
            text-align: center;
            cursor: pointer;
            transition: var(--transition);
        }

        .upload-area:hover {
            border-color: var(--primary-color);
            background: rgba(255, 107, 53, 0.05);
        }

        /* Pricing Display */
        .price-display {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        /* Discount Badge */
        .discount-badge {
            background: linear-gradient(135deg, #00b894, #00a085);
            color: white;
            padding: 0.25rem 0.5rem;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 600;
        }
    </style>
    """, unsafe_allow_html=True)


# ==================== ICON DEFINITIONS ====================

ICONS = {
    # Navigation icons
    'home': '🏠',
    'menu': '🍽️',
    'cart': '🛒',
    'track': '📍',
    'contact': '📞',
    'admin': '👨‍💼',
    'settings': '⚙️',
    'logout': '🚪',

    # Food icons
    'food': '🍴',
    'veg': '🥗',
    'nonveg': '🍗',
    'breakfast': '🥞',
    'lunch': '🍱',
    'dinner': '🍲',
    'snacks': '🍿',
    'dessert': '🍰',
    'beverages': '🥤',

    # Status icons
    'pending': '⏳',
    'processing': '👨‍🍳',
    'ready': '✅',
    'delivered': '🚚',
    'cancelled': '❌',
    'success': '✅',
    'error': '❌',
    'warning': '⚠️',
    'info': 'ℹ️',

    # Action icons
    'add': '➕',
    'remove': '➖',
    'edit': '✏️',
    'delete': '🗑️',
    'search': '🔍',
    'filter': '🎯',
    'sort': '📊',
    'refresh': '🔄',
    'save': '💾',
    'print': '🖨️',

    # Payment icons
    'cod': '💵',
    'upi': '📱',
    'qr': '📱',
    'card': '💳',

    # Social icons
    'whatsapp': '💬',
    'instagram': '📸',
    'facebook': '👍',
    'phone': '📞',
    'email': '📧',
    'location': '📍',
    'clock': '🕐',

    # Features
    'star': '⭐',
    'star_empty': '☆',
    'heart': '❤️',
    'fire': '🔥',
    'offer': '🏷️',
    'delivery': '🚀',
    'favorite': '♥️',

    # Categories
    'category_breakfast': '🥞',
    'category_lunch': '🍱',
    'category_dinner': '🍲',
    'category_snacks': '🍿',
    'category_dessert': '🍰',
    'category_beverages': '🥤',
    'category_main': '🍛',

    # Restaurant
    'restaurant': '🏪',
    'chef': '👨‍🍳',
    'timer': '⏱️',
}


# ==================== UTILITY FUNCTIONS ====================

def format_price(amount: float, currency: str = '₹') -> str:
    """Format price with currency symbol"""
    return f"{currency}{amount:,.2f}"


def format_time(time_str: str) -> str:
    """Format time to 12-hour format"""
    try:
        from datetime import datetime
        dt = datetime.strptime(time_str, '%H:%M')
        return dt.strftime('%I:%M %p')
    except:
        return time_str


def get_formatted_date(date_str: str, format: str = '%d %b %Y, %I:%M %p') -> str:
    """Format date string"""
    try:
        from datetime import datetime
        dt = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        return dt.strftime(format)
    except:
        return date_str


def generate_id(prefix: str = 'ID') -> str:
    """Generate unique ID"""
    date_part = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"{prefix}{date_part}{random_part}"


def calculate_discount(price: float, offer_price: float) -> float:
    """Calculate discount percentage"""
    if price > 0 and offer_price > 0:
        return round(((price - offer_price) / price) * 100, 0)
    return 0


def get_star_rating(rating: float) -> str:
    """Get star rating string"""
    full_stars = int(rating)
    half_star = 1 if (rating - full_stars) >= 0.5 else 0
    empty_stars = 5 - full_stars - half_star
    return '★' * full_stars + ('½' if half_star else '') + '☆' * empty_stars


def validate_phone(phone: str) -> bool:
    """Validate phone number (Indian format)"""
    pattern = r'^[6-9]\d{9}$'
    return bool(re.match(pattern, phone.replace(' ', '').replace('+91', '')))


def validate_pincode(pincode: str) -> bool:
    """Validate Indian pincode"""
    pattern = r'^[1-9][0-9]{5}$'
    return bool(re.match(pattern, pincode))


def validate_email(email: str) -> bool:
    """Validate email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + '...'


def get_image_base64(image_path: str) -> Optional[str]:
    """Convert image to base64 string"""
    try:
        if os.path.exists(image_path):
            with open(image_path, 'rb') as img_file:
                return base64.b64encode(img_file.read()).decode()
    except Exception:
        pass
    return None


def save_uploaded_image(uploaded_file, save_path: str) -> bool:
    """Save uploaded image to specified path"""
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(save_path), exist_ok=True)

        # Save image
        image = Image.open(uploaded_file)
        # Resize if needed
        if image.width > 800 or image.height > 800:
            image.thumbnail((800, 800))
        image.save(save_path, quality=85, optimize=True)
        return True
    except Exception as e:
        st.error(f"Error saving image: {str(e)}")
        return False


def get_estimated_delivery_time(preparation_time: int, distance_km: float = 5) -> str:
    """Calculate estimated delivery time"""
    # Assume average delivery speed is 20 km/h + preparation time
    travel_time = (distance_km / 20) * 60  # in minutes
    total_time = preparation_time + travel_time
    return f"{int(total_time)} - {int(total_time + 10)} mins"


def get_order_status_color(status: str) -> str:
    """Get color for order status"""
    status_colors = {
        'Order Received': '#74b9ff',
        'Preparing': '#fdcb6e',
        'Ready': '#00cec9',
        'Picked Up': '#a29bfe',
        'Out for Delivery': '#0984e3',
        'Delivered': '#00b894',
        'Cancelled': '#d63031',
        'Rejected': '#d63031'
    }
    return status_colors.get(status, '#636e72')


def get_order_status_icon(status: str) -> str:
    """Get icon for order status"""
    status_icons = {
        'Order Received': '📋',
        'Preparing': '👨‍🍳',
        'Ready': '✅',
        'Picked Up': '📦',
        'Out for Delivery': '🚚',
        'Delivered': '🎉',
        'Cancelled': '❌',
        'Rejected': '🚫'
    }
    return status_icons.get(status, '📌')


def calculate_cart_total(cart_items: List[Dict], delivery_charges: float = 0,
                        gst_percentage: float = 5, discount: float = 0,
                        free_delivery_above: float = 500) -> Dict[str, float]:
    """Calculate cart totals"""
    subtotal = sum(item.get('price', 0) * item.get('quantity', 1) for item in cart_items)

    # Apply discount
    discount_amount = discount if discount > 0 else 0

    # Calculate GST on discounted subtotal
    discounted_subtotal = subtotal - discount_amount
    gst_amount = round(discounted_subtotal * (gst_percentage / 100), 2)

    # Delivery charges (free above threshold)
    if discounted_subtotal >= free_delivery_above:
        actual_delivery = 0
    else:
        actual_delivery = delivery_charges

    grand_total = discounted_subtotal + gst_amount + actual_delivery

    return {
        'subtotal': subtotal,
        'discount': discount_amount,
        'gst_percentage': gst_percentage,
        'gst_amount': gst_amount,
        'delivery_charges': actual_delivery,
        'grand_total': grand_total,
        'savings': discount_amount + (delivery_charges if actual_delivery == 0 else 0)
    }


def apply_coupon(cart_total: Dict, coupon: Dict) -> Dict:
    """Apply coupon discount to cart"""
    if not coupon:
        return cart_total

    discount = 0
    if coupon['discount_type'] == 'percentage':
        discount = cart_total['subtotal'] * (coupon['discount_value'] / 100)
        if coupon['max_discount'] > 0:
            discount = min(discount, coupon['max_discount'])
    else:  # fixed amount
        discount = coupon['discount_value']

    # Apply discount
    updated_total = calculate_cart_total(
        [],
        delivery_charges=cart_total['delivery_charges'] if cart_total['subtotal'] - discount < 500 else 0,
        gst_percentage=cart_total['gst_percentage'],
        discount=discount,
        free_delivery_above=500
    )
    updated_total['subtotal'] = cart_total['subtotal']
    updated_total['coupon_code'] = coupon['code']
    updated_total['coupon_discount'] = discount

    return updated_total


def get_category_icon(category: str) -> str:
    """Get icon for food category"""
    category_icons = {
        'Breakfast': '🥞',
        'Lunch': '🍱',
        'Dinner': '🍲',
        'Snacks': '🍿',
        'Dessert': '🍰',
        'Beverages': '🥤',
        'Main Course': '🍛',
        'Starters': '🥗',
        'Soups': '🥣',
        'Salads': '🥙',
        'Sides': '🍟',
        'Italian': '🍝',
        'Chinese': '🥡',
        'Indian': '🍛',
        'Thai': '🍜',
        'Mexican': '🌮',
    }
    return category_icons.get(category, '🍽️')


def get_default_food_image() -> str:
    """Get path to default food image"""
    return "https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500"


def get_food_image_url(image_path: str) -> str:
    """Get food image URL, fallback to default if not available"""
    if image_path and os.path.exists(image_path):
        return image_path
    return get_default_food_image()


def send_notification(title: str, message: str, icon: str = '🔔'):
    """Display notification in Streamlit"""
    st.toast(f"{icon} {title}: {message}")


def show_success_message(message: str):
    """Display success message"""
    st.markdown(f'<div class="success-message">{ICONS["success"]} {message}</div>',
                unsafe_allow_html=True)


def show_error_message(message: str):
    """Display error message"""
    st.markdown(f'<div class="error-message">{ICONS["error"]} {message}</div>',
                unsafe_allow_html=True)


def show_warning_message(message: str):
    """Display warning message"""
    st.markdown(f'<div class="warning-message">{ICONS["warning"]} {message}</div>',
                unsafe_allow_html=True)


def create_html_card(content: str, style: str = '') -> str:
    """Create HTML card with content"""
    return f'''
    <div class="card animate-fade-in" style="{style}">
        {content}
    </div>
    '''


def create_food_card(food: Dict, on_click: callable = None) -> str:
    """Create HTML food card"""
    image_url = get_food_image_url(food.get('image_path', ''))
    veg_badge = 'badge-veg' if food.get('food_type') == 'Veg' else 'badge-nonveg'
    veg_text = 'Veg' if food.get('food_type') == 'Veg' else 'Non Veg'

    # Availability badge
    if food.get('availability', 1) == 1 and food.get('quantity_available', 0) > 10:
        avail_badge = 'availability-high'
        avail_text = 'In Stock'
    elif food.get('quantity_available', 0) > 0:
        avail_badge = 'availability-low'
        avail_text = f"{food.get('quantity_available')} left"
    else:
        avail_badge = 'availability-out'
        avail_text = 'Out of Stock'

    # Special badges
    special_badge = ''
    if food.get('today_special', 0):
        special_badge = f'<span class="badge badge-special"> {ICONS["fire"]} Today\'s Special</span>'
    elif food.get('featured', 0):
        special_badge = f'<span class="badge badge-special"> {ICONS["star"]} Featured</span>'

    # Price display
    if food.get('offer_price', 0) > 0:
        discount = calculate_discount(food['price'], food['offer_price'])
        price_html = f'''
            <span class="food-price">{format_price(food['offer_price'])}</span>
            <span class="food-original-price">{format_price(food['price'])}</span>
            <span class="discount-badge">{discount:.0f}% OFF</span>
        '''
    else:
        price_html = f'<span class="food-price">{format_price(food['price'])}</span>'

    return f'''
    <div class="food-card animate-fade-in">
        <div style="overflow: hidden; position: relative;">
            <img src="{image_url}" alt="{food['name']}">
            {special_badge if special_badge else ''}
        </div>
        <div class="food-card-body">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                <h4 class="food-title" style="margin: 0;">{truncate_text(food['name'], 25)}</h4>
                <span class="badge {veg_badge}">{veg_text}</span>
            </div>
            <p class="food-description">{truncate_text(food.get('description', ''), 60)}</p>
            <div style="display: flex; align-items: center; justify-content: space-between; margin-top: 1rem;">
                <div class="price-display">
                    {price_html}
                </div>
                <span class="rating">
                    {ICONS["star"]} {food.get('rating', 4.0):.1f}
                </span>
            </div>
            <div style="margin-top: 0.75rem; display: flex; justify-content: space-between; align-items: center;">
                <span class="badge {avail_badge}">{avail_text}</span>
                <span style="font-size: 0.8rem; color: var(--text-muted);">
                    {ICONS["timer"]} {food.get('preparation_time', 30)} mins
                </span>
            </div>
        </div>
    </div>
    '''


def get_business_hours_status(opening_time: str, closing_time: str) -> tuple:
    """Check if business is currently open"""
    try:
        now = datetime.now()
        open_hour, open_min = map(int, opening_time.split(':'))
        close_hour, close_min = map(int, closing_time.split(':'))

        open_time = now.replace(hour=open_hour, minute=open_min, second=0)
        close_time = now.replace(hour=close_hour, minute=close_min, second=0)

        # Handle overnight hours
        if close_time < open_time:
            if now < open_time:
                return True, "Open 24 Hours"
            return now >= open_time, "Open 24 Hours"

        is_open = open_time <= now <= close_time
        if is_open:
            return True, f"Open until {format_time(closing_time)}"
        else:
            if now < open_time:
                return False, f"Opens at {format_time(opening_time)}"
            return False, f"Closed. Opens at {format_time(opening_time)}"
    except Exception:
        return True, "Hours not set"


def clean_input(text: str) -> str:
    """Sanitize user input"""
    if not text:
        return ''
    # Remove potential XSS characters
    forbidden = ['<', '>', '{', '}', '[', ']', '\\', '/', ':', ';', '|']
    for char in forbidden:
        text = text.replace(char, '')
    return text.strip()


def format_phone_number(phone: str) -> str:
    """Format phone number for display"""
    phone = phone.replace(' ', '').replace('+91', '')
    if len(phone) == 10:
        return f"+91 {phone[:5]} {phone[5:]}"
    return phone


# ==================== SESSION STATE HELPERS ====================

def init_session_state():
    """Initialize default session state values"""
    defaults = {
        'cart': [],
        'customer_phone': '',
        'customer_name': '',
        'is_admin': False,
        'dark_mode': False,
        'favorites': [],
        'recently_viewed': [],
        'coupons_applied': [],
        'notifications': [],
        'last_order_id': None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_cart_items() -> List[Dict]:
    """Get cart items from session state"""
    return st.session_state.get('cart', [])


def add_to_cart(food: Dict, quantity: int = 1) -> bool:
    """Add item to cart"""
    cart = st.session_state.get('cart', [])
    food_id = food.get('id')

    # Check if item already in cart
    existing_item = next((item for item in cart if item.get('id') == food_id), None)

    if existing_item:
        # Update quantity
        existing_item['quantity'] += quantity
    else:
        # Add new item
        cart_item = {
            'id': food_id,
            'name': food['name'],
            'price': food.get('offer_price', 0) if food.get('offer_price', 0) > 0 else food['price'],
            'original_price': food['price'],
            'quantity': quantity,
            'image_path': food.get('image_path', ''),
            'food_type': food.get('food_type', 'Veg'),
            'preparation_time': food.get('preparation_time', 30)
        }
        cart.append(cart_item)

    st.session_state['cart'] = cart
    return True


def update_cart_quantity(food_id: int, quantity: int) -> bool:
    """Update item quantity in cart"""
    cart = st.session_state.get('cart', [])
    item = next((item for item in cart if item.get('id') == food_id), None)

    if item:
        if quantity <= 0:
            cart.remove(item)
        else:
            item['quantity'] = quantity
        st.session_state['cart'] = cart
        return True
    return False


def remove_from_cart(food_id: int) -> bool:
    """Remove item from cart"""
    cart = st.session_state.get('cart', [])
    cart = [item for item in cart if item.get('id') != food_id]
    st.session_state['cart'] = cart
    return True


def clear_cart():
    """Clear all items from cart"""
    st.session_state['cart'] = []


def get_cart_count() -> int:
    """Get total number of items in cart"""
    cart = st.session_state.get('cart', [])
    return sum(item.get('quantity', 0) for item in cart)


def get_cart_total_quantity() -> int:
    """Get total number of unique items in cart"""
    return len(st.session_state.get('cart', []))


# ==================== THEME HELPERS ====================

def toggle_theme():
    """Toggle between light and dark mode"""
    st.session_state['dark_mode'] = not st.session_state.get('dark_mode', False)
    return st.session_state['dark_mode']


def get_theme_mode() -> str:
    """Get current theme mode"""
    return 'dark' if st.session_state.get('dark_mode', False) else 'light'


def apply_dark_mode_css():
    """Apply dark mode CSS"""
    if st.session_state.get('dark_mode', False):
        st.markdown("""
        <style>
            .main, div[data-testid='stAppViewBlockContainer'] {
                background-color: #1a1a2e !important;
            }
            section[data-testid='stSidebar'] > div {
                background-color: #16213e !important;
            }
            div[data-testid='stSidebarNavContent'] {
                background-color: #16213e !important;
            }
            .stMarkdown, p, h1, h2, h3, h4, h5, h6, div[data-testid='stHeading'] {
                color: #f8f9fa !important;
            }
            .stTextInput input {
                background-color: #16213e !important;
                color: #f8f9fa !important;
                border-color: #2d3436 !important;
            }
            .stSelectbox > div > div {
                background-color: #16213e !important;
                color: #f8f9fa !important;
                border-color: #2d3436 !important;
            }
            div[data-testid='stSidebarNavContent'] a {
                color: #f8f9fa !important;
            }
            div[data-testid='stSidebarNavContent'] a span {
                color: #f8f9fa !important;
            }
        </style>
        """, unsafe_allow_html=True)


# ==================== NAVIGATION HELPERS ====================

def render_navigation():
    """Render side navigation"""
    nav_items = [
        {'name': 'Home', 'icon': ICONS['home'], 'page': 'Home'},
        {'name': 'Menu', 'icon': ICONS['menu'], 'page': 'Menu'},
        {'name': f'Cart ({get_cart_count()})' if get_cart_count() > 0 else 'Cart',
         'icon': ICONS['cart'], 'page': 'Cart'},
        {'name': 'Track Order', 'icon': ICONS['track'], 'page': 'Track_Order'},
        {'name': 'Contact', 'icon': ICONS['contact'], 'page': 'Contact'},
    ]

    return nav_items


def switch_page(page_name: str):
    """Switch to a specific page"""
    st.session_state['current_page'] = page_name
    st.rerun()


# ==================== DECORATORS ====================

def admin_required(func):
    """Decorator to check admin authentication"""
    def wrapper(*args, **kwargs):
        if not st.session_state.get('is_admin', False):
            st.warning("Please login as admin to access this page")
            return None
        return func(*args, **kwargs)
    return wrapper


def cart_required(func):
    """Decorator to check if cart has items"""
    def wrapper(*args, **kwargs):
        if get_cart_count() == 0:
            st.warning("Your cart is empty!")
            return None
        return func(*args, **kwargs)
    return wrapper


# ==================== FILE HANDLING ====================

def ensure_directories():
    """Ensure all required directories exist"""
    dirs = ['database', 'assets', 'food_images', 'pages']
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d, exist_ok=True)


def get_file_extension(filename: str) -> str:
    """Get file extension"""
    return os.path.splitext(filename)[1].lower()


def is_valid_image(file_extension: str) -> bool:
    """Check if file is a valid image"""
    valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    return file_extension.lower() in valid_extensions


def generate_unique_filename(original_filename: str, prefix: str = '') -> str:
    """Generate unique filename"""
    extension = get_file_extension(original_filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    random_str = ''.join(random.choices(string.ascii_lowercase, k=6))
    return f"{prefix}_{timestamp}_{random_str}{extension}"


# ==================== DATA EXPORT ====================

def export_to_csv(data: List[Dict], filename: str = 'export.csv'):
    """Export data to CSV"""
    import pandas as pd
    df = pd.DataFrame(data)
    csv = df.to_csv(index=False)
    return csv


def export_to_json(data: Any, filename: str = 'export.json') -> str:
    """Export data to JSON"""
    import json
    return json.dumps(data, indent=2, default=str)


# ==================== INITIALIZATION ====================

def initialize_app():
    """Initialize the application"""
    # Ensure directories exist
    ensure_directories()

    # Initialize session state
    init_session_state()

    # Load CSS
    load_css()

    # Apply dark mode if set
    apply_dark_mode_css()
