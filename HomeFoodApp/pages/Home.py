"""
Home Page for Home Food Ordering Application
Displays hero section, special items, categories, popular foods, and reviews.
"""

import streamlit as st
from database import Database
from utils import (
    ICONS, format_price, truncate_text, add_to_cart,
    get_cart_count, get_business_hours_status, format_time
)


def render():
    """Render the home page"""
    db = Database()
    settings = db.get_all_settings()

    # Business info
    business_name = settings.get('business_name', 'Home Kitchen')
    tagline = settings.get('business_tagline', 'Delicious Home-Cooked Food')
    phone = settings.get('phone_number', '+91 9876543210')
    whatsapp = settings.get('whatsapp_number', '+919876543210')
    instagram = settings.get('instagram_link', '')

    # Hero Banner
    render_hero_banner(business_name, tagline, phone, whatsapp)

    # Quick Features
    render_quick_features()

    st.divider()

    # Search Section
    render_search_section()

    st.divider()

    # Today's Special
    render_today_special(db)

    # Categories
    render_categories()

    st.divider()

    # Popular Items
    render_popular_items(db)

    st.divider()

    # Customer Reviews
    render_reviews(db)

    st.divider()

    # Contact Buttons
    render_contact_buttons(whatsapp, instagram, phone)

    # Footer
    render_footer_section(settings)


def render_hero_banner(name, tagline, phone, whatsapp):
    """Render hero banner using Pexels image"""
    # Use Pexels food image
    banner_url = "https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=1200"

    st.markdown(f'''
    <div style="position: relative; border-radius: 20px; overflow: hidden;
                box-shadow: 0 10px 40px rgba(255, 107, 53, 0.25); margin-bottom: 2rem;">
        <!-- Banner Image -->
        <img src="{banner_url}" style="width: 100%; height: 400px; object-fit: cover; display: block;">

        <!-- Gradient Overlay -->
        <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0;
                    background: linear-gradient(135deg, rgba(255, 107, 53, 0.85) 0%, rgba(229, 90, 43, 0.9) 100%);">
        </div>

        <!-- Content -->
        <div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
                    text-align: center; color: white; width: 90%; max-width: 700px;">
            <h1 style="font-size: 3.5rem; font-weight: 700; margin: 0;
                       text-shadow: 2px 4px 10px rgba(0,0,0,0.2);
                       letter-spacing: -1px;">
                {ICONS['restaurant']} {name}
            </h1>
            <p style="font-size: 1.35rem; margin: 1.5rem 0 2.5rem 0; opacity: 0.95;
                      font-weight: 400; line-height: 1.6;">
                {tagline}
            </p>
            <div style="display: flex; gap: 1.5rem; justify-content: center; flex-wrap: wrap;">
                <a href="tel:{phone}" style="background: white; color: #ff6b35;
                           padding: 16px 32px; border-radius: 50px; text-decoration: none;
                           font-weight: 600; display: inline-flex; align-items: center; gap: 10px;
                           box-shadow: 0 4px 15px rgba(0,0,0,0.2); transition: all 0.3s ease;">
                    {ICONS['phone']} Order Now
                </a>
                <a href="https://wa.me/{whatsapp.replace('+', '').replace(' ', '')}" target="_blank"
                   style="background: #25D366; color: white;
                          padding: 16px 32px; border-radius: 50px; text-decoration: none;
                          font-weight: 600; display: inline-flex; align-items: center; gap: 10px;
                          box-shadow: 0 4px 15px rgba(0,0,0,0.2); transition: all 0.3s ease;">
                    {ICONS['whatsapp']} WhatsApp
                </a>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_quick_features():
    """Render quick feature highlights"""
    features = [
        {"icon": ICONS['timer'], "title": "30 Min", "subtitle": "Fast Delivery"},
        {"icon": ICONS['food'], "title": "50+", "subtitle": "Dishes"},
        {"icon": ICONS['star'], "title": "4.8", "subtitle": "Rating"},
        {"icon": ICONS['fire'], "title": "1000+", "subtitle": "Orders"},
    ]

    feature_html = '<div style="display: flex; justify-content: center; gap: 2rem; margin: 2rem 0; flex-wrap: wrap;">'

    for f in features:
        feature_html += f'''
        <div style="text-align: center; padding: 1.25rem 2rem; background: white;
                    border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.06);
                    min-width: 120px;">
            <div style="font-size: 2rem;">{f['icon']}</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: #ff6b35; margin: 0.5rem 0 0.25rem 0;">
                {f['title']}
            </div>
            <div style="font-size: 0.85rem; color: #636e72;">{f['subtitle']}</div>
        </div>
        '''

    feature_html += '</div>'
    st.markdown(feature_html, unsafe_allow_html=True)


def render_search_section():
    """Render search section"""
    st.subheader(f"{ICONS['search']} Find Your Favorite Food")

    col1, col2, col3 = st.columns([4, 1, 1])

    with col1:
        search_query = st.text_input(
            "Search",
            placeholder="Search for dishes, cuisines, categories...",
            label_visibility="collapsed"
        )

    with col2:
        search_btn = st.button("Search", use_container_width=True, type="primary")

    with col3:
        menu_btn = st.button("View All", use_container_width=True)

    if menu_btn:
        st.session_state['current_page'] = 'menu'
        st.rerun()


def render_today_special(db):
    """Render today's special items"""
    special_items = db.get_today_special()

    if not special_items:
        return

    st.subheader(f"{ICONS['fire']} Today's Special")

    cols = st.columns(min(len(special_items), 4))

    for idx, item in enumerate(special_items[:4]):
        with cols[idx]:
            render_food_item_card(item, db)


def render_categories():
    """Render food categories"""
    st.subheader(f"{ICONS['menu']} Browse Categories")

    categories = [
        {"name": "Breakfast", "icon": "🥞", "color": "#FFB84D"},
        {"name": "Lunch", "icon": "🍱", "color": "#4CAF50"},
        {"name": "Dinner", "icon": "🍲", "color": "#2196F3"},
        {"name": "Snacks", "icon": "🍿", "color": "#E91E63"},
        {"name": "Dessert", "icon": "🍰", "color": "#9C27B0"},
        {"name": "Beverages", "icon": "🥤", "color": "#00BCD4"},
    ]

    cols = st.columns(6)

    for idx, cat in enumerate(categories):
        with cols[idx]:
            st.markdown(f'''
            <div style="text-align: center; padding: 1.5rem 1rem; background: white;
                        border-radius: 16px; box-shadow: 0 2px 10px rgba(0,0,0,0.06);
                        cursor: pointer; transition: all 0.3s ease; border: 2px solid transparent;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">{cat['icon']}</div>
                <div style="font-weight: 500; color: #2d3436;">{cat['name']}</div>
            </div>
            ''', unsafe_allow_html=True)

            if st.button("View", key=f"cat_btn_{cat['name']}", use_container_width=True):
                st.session_state['current_page'] = 'menu'
                st.session_state['filter_category'] = cat['name']
                st.rerun()


def render_popular_items(db):
    """Render popular items"""
    popular = db.get_popular_foods(8)

    if not popular:
        return

    st.subheader(f"{ICONS['star']} Popular Items")

    cols = st.columns(4)

    for idx, item in enumerate(popular[:8]):
        with cols[idx % 4]:
            render_food_item_card(item, db)

    # View all button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("View Full Menu", use_container_width=True, type="primary"):
            st.session_state['current_page'] = 'menu'
            st.rerun()


def render_food_item_card(food, db):
    """Render a food item card"""
    # Image URL
    image_url = food.get('image_path') or "https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500"

    # Price display
    if food.get('offer_price', 0) > 0:
        price_html = f'<span style="color: #ff6b35; font-weight: 700; font-size: 1.2rem;">₹{int(food["offer_price"])}</span><span style="text-decoration: line-through; color: #999; font-size: 0.9rem; margin-left: 6px;">₹{int(food["price"])}</span>'
    else:
        price_html = f'<span style="color: #ff6b35; font-weight: 700; font-size: 1.2rem;">₹{int(food["price"])}</span>'

    # Badge
    veg_badge = '🥗 Veg' if food.get('food_type') == 'Veg' else '🍗 Non-Veg'
    veg_color = '#00b894' if food.get('food_type') == 'Veg' else '#d63031'
    special_badge = '<span style="position: absolute; top: 12px; right: 12px; background: linear-gradient(135deg, #ff6b35, #e55a2b); color: white; padding: 5px 12px; border-radius: 20px; font-size: 0.7rem; font-weight: 600;">🔥 Special</span>' if food.get('today_special') else ''

    st.markdown(f'''
    <div style="border-radius: 16px; overflow: hidden; background: white;
                box-shadow: 0 4px 20px rgba(0,0,0,0.08); margin-bottom: 1rem;
                transition: all 0.3s ease;">
        <div style="position: relative; height: 160px; overflow: hidden;">
            <img src="{image_url}" style="width: 100%; height: 100%; object-fit: cover;">
            {special_badge}
            <span style="position: absolute; top: 12px; left: 12px; background: {veg_color};
                         color: white; padding: 4px 10px; border-radius: 6px; font-size: 0.75rem; font-weight: 500;">
                {veg_badge}
            </span>
        </div>
        <div style="padding: 1rem;">
            <h4 style="margin: 0 0 0.5rem 0; font-size: 1rem; color: #2d3436; overflow: hidden;
                       text-overflow: ellipsis; white-space: nowrap;">
                {food.get('name', 'Food Item')}
            </h4>
            <p style="margin: 0 0 0.75rem 0; font-size: 0.85rem; color: #636e72;
                      line-height: 1.4; height: 40px; overflow: hidden;">
                {truncate_text(food.get('description', ''), 55)}
            </p>
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>{price_html}</div>
                <div style="color: #ffc107; font-size: 0.85rem;">
                    ⭐ {float(food.get('rating', 4.0)):.1f}
                </div>
            </div>
            <div style="margin-top: 0.5rem; font-size: 0.8rem; color: #999;">
                ⏱️ {food.get('preparation_time', 30)} mins
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)

    # Add to cart button
    if food.get('availability', 1) == 1:
        if st.button(f"+ Add to Cart", key=f"home_add_{food['id']}", use_container_width=True):
            add_to_cart(food)
            st.toast(f"Added {food['name']} to cart! 🛒", icon="✅")
    else:
        st.button("Out of Stock", disabled=True, use_container_width=True)


def render_reviews(db):
    """Render customer reviews"""
    st.subheader(f"{ICONS['star']} Customer Reviews")

    reviews = db.get_recent_reviews(6)

    if not reviews:
        st.markdown('''
        <div style="text-align: center; padding: 2rem; background: #f8f9fa;
                    border-radius: 16px; color: #636e72;">
            <p style="font-size: 1rem;">Be the first to leave a review! 🌟</p>
        </div>
        ''', unsafe_allow_html=True)
        return

    cols = st.columns(3)

    for idx, review in enumerate(reviews[:6]):
        with cols[idx % 3]:
            initial = review['customer_name'][0].upper() if review['customer_name'] else 'A'
            rating = int(review.get('rating', 5))
            stars = '⭐' * rating

            st.markdown(f'''
            <div style="background: white; padding: 1.25rem; border-radius: 16px;
                        box-shadow: 0 2px 10px rgba(0,0,0,0.06); margin-bottom: 1rem;">
                <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
                    <div style="width: 45px; height: 45px; background: linear-gradient(135deg, #ff6b35, #e55a2b);
                                border-radius: 50%; display: flex; align-items: center;
                                justify-content: center; color: white; font-weight: 600; font-size: 1.1rem;">
                        {initial}
                    </div>
                    <div style="margin-left: 0.75rem;">
                        <p style="margin: 0; font-weight: 600; color: #2d3436;">{review['customer_name']}</p>
                        <p style="margin: 0; font-size: 0.85rem; color: #ffc107;">{stars}</p>
                    </div>
                </div>
                <p style="margin: 0; font-size: 0.9rem; color: #636e72; font-style: italic; line-height: 1.5;">
                    "{truncate_text(review.get('review_text', 'Great food and fast delivery!'), 80)}"
                </p>
            </div>
            ''', unsafe_allow_html=True)


def render_contact_buttons(whatsapp, instagram, phone):
    """Render contact buttons"""
    st.subheader(f"{ICONS['contact']} Get in Touch")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f'''
        <a href="tel:{phone}" style="text-decoration: none;">
            <div style="background: linear-gradient(135deg, #ff6b35, #e55a2b);
                        color: white; padding: 1.5rem; border-radius: 16px; text-align: center;
                        box-shadow: 0 4px 15px rgba(255, 107, 53, 0.3);">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">{ICONS['phone']}</div>
                <div style="font-weight: 600;">Call Us</div>
                <div style="font-size: 0.85rem; opacity: 0.9;">{phone}</div>
            </div>
        </a>
        ''', unsafe_allow_html=True)

    with col2:
        if whatsapp:
            st.markdown(f'''
            <a href="https://wa.me/{whatsapp.replace('+', '').replace(' ', '')}" target="_blank"
               style="text-decoration: none;">
                <div style="background: #25D366; color: white; padding: 1.5rem;
                            border-radius: 16px; text-align: center;
                            box-shadow: 0 4px 15px rgba(37, 211, 102, 0.3);">
                    <div style="font-size: 2rem; margin-bottom: 0.5rem;">{ICONS['whatsapp']}</div>
                    <div style="font-weight: 600;">WhatsApp</div>
                    <div style="font-size: 0.85rem; opacity: 0.9;">Message Us</div>
                </div>
            </a>
            ''', unsafe_allow_html=True)

    with col3:
        if instagram:
            st.markdown(f'''
            <a href="{instagram}" target="_blank" style="text-decoration: none;">
                <div style="background: linear-gradient(135deg, #833AB4, #E1306C, #FCAF45);
                            color: white; padding: 1.5rem; border-radius: 16px; text-align: center;
                            box-shadow: 0 4px 15px rgba(225, 48, 108, 0.3);">
                    <div style="font-size: 2rem; margin-bottom: 0.5rem;">{ICONS['instagram']}</div>
                    <div style="font-weight: 600;">Instagram</div>
                    <div style="font-size: 0.85rem; opacity: 0.9;">Follow Us</div>
                </div>
            </a>
            ''', unsafe_allow_html=True)


def render_footer_section(settings):
    """Render footer section"""
    business_name = settings.get('business_name', 'Home Kitchen')
    address = settings.get('business_address', '')
    phone = settings.get('phone_number', '')
    opening = settings.get('opening_time', '09:00')
    closing = settings.get('closing_time', '22:00')

    is_open, hours_msg = get_business_hours_status(opening, closing)
    status_color = '#00b894' if is_open else '#d63031'

    st.markdown(f'''
    <div style="background: linear-gradient(180deg, #f8f9fa 0%, #ffffff 100%);
                padding: 2rem; border-radius: 20px; text-align: center; margin-top: 2rem;">
        <h3 style="color: #ff6b35; margin-bottom: 0.5rem;">{ICONS['restaurant']} {business_name}</h3>
        <p style="color: #636e72; margin-bottom: 1rem;">{address}</p>
        <div style="background: white; display: inline-flex; align-items: center; gap: 0.5rem;
                    padding: 0.75rem 1.5rem; border-radius: 50px; box-shadow: 0 2px 10px rgba(0,0,0,0.08);">
            <span style="width: 10px; height: 10px; border-radius: 50%; background: {status_color}; display: inline-block;"></span>
            <span style="color: #2d3436; font-weight: 500;">{hours_msg}</span>
        </div>
        <p style="color: #999; font-size: 0.85rem; margin-top: 1.5rem;">© 2024 {business_name}. All rights reserved.</p>
    </div>
    ''', unsafe_allow_html=True)


if __name__ == "__main__":
    render()
