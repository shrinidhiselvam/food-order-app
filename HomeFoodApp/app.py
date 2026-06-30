"""
Main Application Entry Point for Home Food Ordering Application
Streamlit-based web application for a home food ordering business.
"""

import streamlit as st
from streamlit_option_menu import option_menu
from typing import Optional
import os

# Import modules
from database import Database
from utils import (
    ICONS, load_css, init_session_state, get_cart_count,
    apply_dark_mode_css, toggle_theme, get_theme_mode,
    format_time, render_navigation, get_business_hours_status
)
from auth import auth_manager, admin_auth_ui
from admin import admin_panel


def main():
    """Main application entry point"""
    # Page configuration
    st.set_page_config(
        page_title="Home Kitchen - Home Food Ordering",
        page_icon="🍽️",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            'About': "Home Kitchen - Delicious Home-Cooked Food Delivered to Your Door"
        }
    )

    # Load CSS and initialize
    load_css()
    init_session_state()
    apply_dark_mode_css()

    # Initialize database
    db = Database()

    # Check for admin route
    query_params = st.query_params
    if query_params.get("page") == "admin" or st.session_state.get('is_admin', False):
        admin_panel.render()
        return

    # Render sidebar navigation
    render_app_sidebar()

    # Render main content
    render_main_content()


def render_app_sidebar():
    """Render application sidebar"""
    with st.sidebar:
        # Business info
        db = Database()
        business_name = db.get_setting('business_name') or 'Home Kitchen'
        logo_path = db.get_setting('logo_path') or ''

        # Logo
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem 0; margin-bottom: 1rem;">
            <h2 style="color: #ff6b35; margin: 0; font-size: 1.5rem;">{ICONS['restaurant']} {business_name}</h2>
            <p style="color: #636e72; font-size: 0.85rem; margin-top: 0.5rem;">Home Food Delivery</p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # Navigation menu
        selected = option_menu(
            menu_title=None,
            options=['Home', 'Menu', 'Cart', 'Track Order', 'Contact'],
            icons=['house', 'grid', 'cart', 'geo-alt', 'telephone'],
            menu_icon=None,
            default_index=get_current_page_index(),
            styles={
                "container": {"padding": "0"},
                "icon": {"color": "#ff6b35", "font-size": "18px"},
                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "margin": "5px 0",
                    "padding": "12px 15px",
                    "border-radius": "12px",
                },
                "nav-link-selected": {
                    "background-color": "#ff6b35",
                    "color": "white"
                }
            }
        )

        st.session_state['current_page'] = selected.lower().replace(' ', '_')

        st.divider()

        # Cart summary
        cart_count = get_cart_count()
        if cart_count > 0:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #ff6b35, #e55a2b);
                        padding: 1rem; border-radius: 12px; color: white; text-align: center;">
                <p style="margin: 0; font-size: 0.9rem;">{ICONS['cart']} Items in Cart</p>
                <h2 style="margin: 0.5rem 0 0 0;">{cart_count}</h2>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        # Theme toggle
        col1, col2 = st.columns([3, 1])
        with col1:
            st.caption(f"{ICONS['settings']} Theme")
        with col2:
            if st.button("🌙" if get_theme_mode() == 'light' else "☀️", key="theme_toggle"):
                toggle_theme()
                st.rerun()

        # Business hours
        opening = db.get_setting('opening_time') or '09:00'
        closing = db.get_setting('closing_time') or '22:00'
        is_open, hours_message = get_business_hours_status(opening, closing)

        status_color = "#00b894" if is_open else "#d63031"
        st.markdown(f"""
        <div style="background: {status_color}15; padding: 0.75rem; border-radius: 10px;
                    border-left: 3px solid {status_color}; margin-top: 1rem;">
            <p style="margin: 0; color: {status_color}; font-size: 0.85rem;">
                {hours_message}
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # Admin button
        if st.button(f"{ICONS['admin']} Admin Panel", use_container_width=True):
            st.session_state['is_admin'] = False
            st.query_params["page"] = "admin"
            st.rerun()


def get_current_page_index() -> int:
    """Get current page index for navigation"""
    page_map = {'home': 0, 'menu': 1, 'cart': 2, 'track_order': 3, 'contact': 4}
    current = st.session_state.get('current_page', 'home')
    return page_map.get(current, 0)


def render_main_content():
    """Render main content based on selected page"""
    page = st.session_state.get('current_page', 'home')

    if page == 'home':
        render_home_page()
    elif page == 'menu':
        render_menu_page()
    elif page == 'cart':
        render_cart_page()
    elif page == 'track_order':
        render_track_order_page()
    elif page == 'contact':
        render_contact_page()


def render_home_page():
    """Render home page"""
    db = Database()
    settings = db.get_all_settings()

    # Hero section
    render_hero_section(settings)

    # Quick features
    st.markdown("""
    <div style="display: flex; justify-content: space-around; margin: 2rem 0; gap: 1rem;">
        <div style="text-align: center; padding: 1.5rem; background: white; border-radius: 12px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.08); flex: 1;">
            <span style="font-size: 2rem;">👨‍🍳</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 500; color: #2d3436;">Home-Cooked</p>
        </div>
        <div style="text-align: center; padding: 1.5rem; background: white; border-radius: 12px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.08); flex: 1;">
            <span style="font-size: 2rem;">🚀</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 500; color: #2d3436;">Fast Delivery</p>
        </div>
        <div style="text-align: center; padding: 1.5rem; background: white; border-radius: 12px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.08); flex: 1;">
            <span style="font-size: 2rem;">🌿</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 500; color: #2d3436;">Fresh Ingredients</p>
        </div>
        <div style="text-align: center; padding: 1.5rem; background: white; border-radius: 12px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.08); flex: 1;">
            <span style="font-size: 2rem;">💰</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 500; color: #2d3436;">Affordable</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Today's Special
    today_special = db.get_today_special()
    if today_special:
        st.subheader(f"{ICONS['fire']} Today's Special")
        render_food_grid(today_special[:4])
        st.divider()

    # Search bar
    st.subheader(f"{ICONS['search']} Find Your Favorite Food")
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        search_query = st.text_input(
            "Search for dishes, cuisines...",
            placeholder="Search...",
            label_visibility="collapsed"
        )
    with col2:
        if st.button("Search", use_container_width=True, type="primary"):
            if search_query:
                st.session_state['search_query'] = search_query
                st.session_state['current_page'] = 'menu'
                st.rerun()
    with col3:
        if st.button("View All Menu", use_container_width=True):
            st.session_state['current_page'] = 'menu'
            st.rerun()

    st.divider()

    # Categories
    st.subheader(f"{ICONS['menu']} Browse Categories")
    categories = [
        {'name': 'Breakfast', 'icon': '🥞'},
        {'name': 'Lunch', 'icon': '🍱'},
        {'name': 'Dinner', 'icon': '🍲'},
        {'name': 'Snacks', 'icon': '🍿'},
        {'name': 'Dessert', 'icon': '🍰'},
        {'name': 'Beverages', 'icon': '🥤'}
    ]

    cols = st.columns(6)
    for idx, cat in enumerate(categories):
        with cols[idx]:
            st.button(
                f"{cat['icon']} {cat['name']}",
                key=f"cat_{cat['name']}",
                use_container_width=True
            )

    st.divider()

    # Popular Items
    popular_foods = db.get_popular_foods(8)
    if popular_foods:
        st.subheader(f"{ICONS['star']} Popular Items")
        render_food_grid(popular_foods)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("View All Menu", use_container_width=True, type="primary"):
                st.session_state['current_page'] = 'menu'
                st.rerun()
        st.divider()

    # Reviews
    render_reviews_section()

    # Footer
    render_footer(settings)


def render_hero_section(settings: dict):
    """Render hero section"""
    business_name = settings.get('business_name', 'Home Kitchen')
    tagline = settings.get('business_tagline', 'Delicious Home-Cooked Food')
    phone = settings.get('phone_number', '+91 9876543210')
    whatsapp = settings.get('whatsapp_number', '')

    # Use Pexels food image for banner
    banner_url = "https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=1200"

    st.markdown(f'''
    <div style="position: relative; border-radius: 20px; overflow: hidden; margin-bottom: 2rem;
                box-shadow: 0 10px 40px rgba(255, 107, 53, 0.2);">
        <img src="{banner_url}" style="width: 100%; height: 350px; object-fit: cover;
                                        filter: brightness(0.7);">
        <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0;
                    background: linear-gradient(to top, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0.4) 50%, transparent 100%);">
        </div>
        <div style="position: absolute; bottom: 40px; left: 40px; right: 40px; color: white;">
            <h1 style="font-size: 3rem; font-weight: 700; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                {business_name}
            </h1>
            <p style="font-size: 1.25rem; margin: 1rem 0 2rem 0; opacity: 0.95;">
                {tagline}
            </p>
            <div style="display: flex; gap: 1rem;">
                <a href="tel:{phone}" style="background: white; color: #ff6b35; padding: 12px 24px;
                           border-radius: 30px; text-decoration: none; font-weight: 500;
                           display: inline-flex; align-items: center; gap: 0.5rem;">
                    {ICONS['phone']} Call Now
                </a>
                {'<a href="https://wa.me/' + whatsapp.replace("+", "").replace(" ", "") + '" target="_blank" style="background: #25D366; color: white; padding: 12px 24px; border-radius: 30px; text-decoration: none; font-weight: 500; display: inline-flex; align-items: center; gap: 0.5rem;">' + ICONS['whatsapp'] + ' WhatsApp</a>' if whatsapp else ''}
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_food_grid(foods: list):
    """Render food items in a grid"""
    col_count = 4
    cols = st.columns(col_count)

    for idx, food in enumerate(foods):
        with cols[idx % col_count]:
            render_food_card(food)


def render_food_card(food: dict):
    """Render single food card"""
    # Default food image from Pexels
    image_url = food.get('image_path', '') or "https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500"

    card_html = f'''
    <div style="border-radius: 16px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.08);
                background: white; margin-bottom: 1.5rem; transition: all 0.3s ease;
                border: 1px solid #f0f0f0;" class="food-card-hover">
        <div style="position: relative; height: 140px; overflow: hidden;">
            <img src="{image_url}" style="width: 100%; height: 100%; object-fit: cover;">
            {'<span style="position: absolute; top: 10px; right: 10px; background: #ff6b35; color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.7rem; font-weight: 500;">🔥 Special</span>' if food.get('today_special') else ''}
            <span style="position: absolute; top: 10px; left: 10px; background: {'rgba(0, 184, 148, 0.9)' if food.get('food_type') == 'Veg' else 'rgba(214, 48, 49, 0.9)'}; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.7rem;">
                {'🥗 Veg' if food.get('food_type') == 'Veg' else '🍗 Non-Veg'}
            </span>
        </div>
        <div style="padding: 1rem;">
            <h4 style="margin: 0 0 0.5rem 0; font-size: 1rem; color: #2d3436; overflow: hidden;
                       text-overflow: ellipsis; white-space: nowrap;">
                {food.get('name', 'Food Item')}
            </h4>
            <p style="margin: 0 0 0.75rem 0; font-size: 0.8rem; color: #636e72;
                      height: 35px; overflow: hidden;">
                {food.get('description', 'Delicious home-cooked dish')[:60]}...
            </p>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 0.75rem;">
                <div>
                    {'<span style="color: #ff6b35; font-weight: 700; font-size: 1.1rem;">₹' + str(int(food["offer_price"])) + '</span><span style="text-decoration: line-through; color: #999; font-size: 0.8rem; margin-left: 4px;">₹' + str(int(food["price"])) + '</span>' if food.get('offer_price', 0) > 0 else '<span style="color: #ff6b35; font-weight: 700; font-size: 1.1rem;">₹' + str(int(food["price"])) + '</span>'}
                </div>
                <span style="color: #ffc107; font-size: 0.8rem;">
                    {'⭐' * int(food.get('rating', 4))} ({float(food.get('rating', 4)):.1f})
                </span>
            </div>
            <div style="margin-top: 0.75rem; display: flex; gap: 0.5rem;">
                <span style="font-size: 0.75rem; color: #636e72;">
                    ⏱️ {food.get('preparation_time', 30)} mins
                </span>
            </div>
        </div>
    </div>
    '''

    st.markdown(card_html, unsafe_allow_html=True)

    # Add to cart button
    if food.get('availability', 1) == 1 and food.get('quantity_available', 0) > 0:
        if st.button(
            f"{ICONS['add']} Add to Cart",
            key=f"add_{food['id']}",
            use_container_width=True
        ):
            from utils import add_to_cart
            add_to_cart(food)
            st.toast(f"Added {food['name']} to cart! 🛒")
    else:
        st.button("Out of Stock", disabled=True, use_container_width=True)


def render_reviews_section():
    """Render customer reviews"""
    st.subheader(f"{ICONS['star']} What Our Customers Say")

    db = Database()
    reviews = db.get_recent_reviews(6)

    if not reviews:
        st.info("Be the first to leave a review!")
        return

    cols = st.columns(3)
    for idx, review in enumerate(reviews):
        with cols[idx % 3]:
            st.markdown(f'''
            <div style="background: white; padding: 1.25rem; border-radius: 12px;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 1rem;">
                <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                    <div style="width: 40px; height: 40px; background: linear-gradient(135deg, #ff6b35, #e55a2b);
                                border-radius: 50%; display: flex; align-items: center;
                                justify-content: center; color: white; font-weight: 600;">
                        {review['customer_name'][0].upper()}
                    </div>
                    <div style="margin-left: 0.75rem;">
                        <p style="margin: 0; font-weight: 500; color: #2d3436;">{review['customer_name']}</p>
                        <p style="margin: 0; font-size: 0.75rem; color: #ffc107;">
                            {'⭐' * int(review['rating'])}
                        </p>
                    </div>
                </div>
                <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem; color: #636e72; font-style: italic;">
                    "{review.get('review_text', 'Great food!')}"
                </p>
            </div>
            ''', unsafe_allow_html=True)


def render_menu_page():
    """Render menu page - loads from pages/Menu.py"""
    from pages.Menu import render
    render()


def render_cart_page():
    """Render cart page - loads from pages/Cart.py"""
    from pages.Cart import render
    render()


def render_track_order_page():
    """Render track order page - loads from pages/Track_Order.py"""
    from pages.Track_Order import render
    render()


def render_contact_page():
    """Render contact page - loads from pages/Contact.py"""
    from pages.Contact import render
    render()


def render_footer(settings: dict):
    """Render footer section"""
    business_name = settings.get('business_name', 'Home Kitchen')
    phone = settings.get('phone_number', '')
    whatsapp = settings.get('whatsapp_number', '')
    instagram = settings.get('instagram_link', '')
    address = settings.get('business_address', '')

    st.markdown(f'''
    <div style="background: #2d3436; color: white; padding: 3rem 2rem; border-radius: 20px 20px 0 0; margin-top: 3rem;">
        <div style="max-width: 1200px; margin: 0 auto;">
            <div style="display: flex; justify-content: space-between; flex-wrap: wrap; gap: 2rem;">
                <div style="flex: 1; min-width: 200px;">
                    <h3 style="color: #ff6b35; margin-bottom: 1rem;">{ ICONS['restaurant'] } {business_name}</h3>
                    <p style="color: #b2bec3; font-size: 0.9rem;">{address}</p>
                </div>
                <div style="flex: 1; min-width: 200px;">
                    <h4 style="margin-bottom: 1rem;">Contact Us</h4>
                    <p style="margin: 0.5rem 0; color: #b2bec3;">{ICONS['phone']} {phone}</p>
                    {'<p style="margin: 0.5rem 0; color: #b2bec3;">' + ICONS['whatsapp'] + ' ' + whatsapp + '</p>' if whatsapp else ''}
                </div>
                <div style="flex: 1; min-width: 200px;">
                    <h4 style="margin-bottom: 1rem;">Follow Us</h4>
                    <div style="display: flex; gap: 1rem;">
                        {'<a href="' + instagram + '" target="_blank" style="color: #b2bec3; text-decoration: none;">' + ICONS['instagram'] + ' Instagram</a>' if instagram else ''}
                    </div>
                </div>
            </div>
            <div style="text-align: center; margin-top: 2rem; padding-top: 2rem; border-top: 1px solid #636e72;">
                <p style="color: #636e72; font-size: 0.85rem;">© 2024 {business_name}. All rights reserved.</p>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
