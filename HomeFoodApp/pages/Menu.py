"""
Menu Page for Home Food Ordering Application
Displays all food items with filters, search, and sorting options.
"""

import streamlit as st
from database import Database
from utils import (
    ICONS, format_price, truncate_text, add_to_cart,
    get_cart_count, calculate_discount, get_category_icon
)


def render():
    """Render the menu page"""
    db = Database()
    settings = db.get_all_settings()

    # Page header
    st.title(f"{ICONS['menu']} Our Menu")

    # Cart count indicator
    cart_count = get_cart_count()
    if cart_count > 0:
        col1, col2 = st.columns([4, 1])
        with col2:
            if st.button(f"🛒 Cart ({cart_count})", use_container_width=True, type="primary"):
                st.session_state['current_page'] = 'cart'
                st.rerun()

    st.markdown("---")

    # Filters and search
    render_filters_section(db)

    # Food items grid
    render_food_items(db)


def render_filters_section(db):
    """Render filters and search section"""
    col1, col2, col3, col4 = st.columns([3, 2, 2, 2])

    with col1:
        search_query = st.text_input(
            f"{ICONS['search']} Search",
            placeholder="Search dishes, cuisines...",
            key="menu_search"
        )
        st.session_state['menu_search'] = search_query

    with col2:
        # Food type filter
        type_filter = st.selectbox(
            "Food Type",
            ['All', 'Veg', 'Non Veg'],
            key="type_filter"
        )
        st.session_state['type_filter'] = type_filter

    with col3:
        # Category filter
        categories = ['All', 'Breakfast', 'Lunch', 'Dinner', 'Snacks', 'Dessert', 'Beverages']
        category_filter = st.selectbox(
            "Category",
            categories,
            key="category_filter",
            index=categories.index(st.session_state.get('filter_category', 'All')) if st.session_state.get('filter_category', 'All') in categories else 0
        )
        st.session_state['cat_filter'] = category_filter

    with col4:
        # Sort option
        sort_option = st.selectbox(
            "Sort By",
            ['Default', 'Price: Low to High', 'Price: High to Low', 'Rating', 'Preparation Time'],
            key="sort_option"
        )
        st.session_state['sort_opt'] = sort_option


def render_food_items(db):
    """Render food items grid"""
    # Get all foods
    foods = db.get_all_foods()

    # Apply filters
    foods = apply_filters(foods, db)

    # Apply sorting
    foods = apply_sorting(foods)

    # Show count
    st.caption(f"Showing {len(foods)} items")

    # Filter pills/tags for quick filtering
    render_quick_filters()

    # Render in columns
    if not foods:
        st.markdown("""
        <div style="text-align: center; padding: 4rem 2rem; background: #f8f9fa; border-radius: 20px;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">🍽️</div>
            <h3 style="color: #2d3436; margin-bottom: 0.5rem;">No items found</h3>
            <p style="color: #636e72;">Try adjusting your filters or search terms</p>
        </div>
        """, unsafe_allow_html=True)
        return

    # Display items in 4-column grid
    cols = st.columns(4)

    for idx, food in enumerate(foods):
        with cols[idx % 4]:
            render_food_card(food, db)


def render_quick_filters():
    """Render quick filter buttons"""
    st.markdown("##### Quick Filters")

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:
        if st.button("🥗 Veg Only", use_container_width=True,
                    type="primary" if st.session_state.get('type_filter') == 'Veg' else "secondary"):
            st.session_state['type_filter'] = 'Veg'
            st.rerun()

    with col2:
        if st.button("🍗 Non Veg", use_container_width=True,
                    type="primary" if st.session_state.get('type_filter') == 'Non Veg' else "secondary"):
            st.session_state['type_filter'] = 'Non Veg'
            st.rerun()

    with col3:
        if st.button("🔥 Specials", use_container_width=True):
            st.session_state['show_specials_only'] = not st.session_state.get('show_specials_only', False)
            st.rerun()

    with col4:
        if st.button("⭐ Featured", use_container_width=True):
            st.session_state['show_featured_only'] = not st.session_state.get('show_featured_only', False)
            st.rerun()

    with col5:
        if st.button("💰 Offers", use_container_width=True):
            st.session_state['show_offers_only'] = not st.session_state.get('show_offers_only', False)
            st.rerun()

    with col6:
        if st.button("🔄 Clear All", use_container_width=True):
            clear_filters()

    st.markdown("---")


def clear_filters():
    """Clear all filters"""
    keys_to_clear = ['menu_search', 'type_filter', 'cat_filter', 'sort_opt',
                    'show_specials_only', 'show_featured_only', 'show_offers_only']
    for key in keys_to_clear:
        if key in st.session_state:
            if key in ['type_filter', 'cat_filter']:
                st.session_state[key] = 'All'
            else:
                st.session_state[key] = None
    st.rerun()


def apply_filters(foods, db):
    """Apply all filters to food list"""
    filtered = foods.copy()

    # Search filter
    search = st.session_state.get('menu_search', '')
    if search:
        filtered = [f for f in filtered if
                   search.lower() in f['name'].lower() or
                   search.lower() in (f.get('description', '') or '').lower() or
                   search.lower() in f.get('category', '').lower()]

    # Type filter
    type_filter = st.session_state.get('type_filter', 'All')
    if type_filter != 'All':
        filtered = [f for f in filtered if f['food_type'] == type_filter]

    # Category filter
    cat_filter = st.session_state.get('cat_filter', 'All')
    if cat_filter != 'All':
        filtered = [f for f in filtered if f['category'] == cat_filter]

    # Specials filter
    if st.session_state.get('show_specials_only'):
        filtered = [f for f in filtered if f.get('today_special') == 1]

    # Featured filter
    if st.session_state.get('show_featured_only'):
        filtered = [f for f in filtered if f.get('featured') == 1]

    # Offers filter
    if st.session_state.get('show_offers_only'):
        filtered = [f for f in filtered if f.get('offer_price', 0) > 0]

    # Only show available items
    filtered = [f for f in filtered if f.get('availability', 1) == 1]

    return filtered


def apply_sorting(foods):
    """Apply sorting to food list"""
    sort_opt = st.session_state.get('sort_opt', 'Default')

    if sort_opt == 'Price: Low to High':
        foods.sort(key=lambda x: x.get('offer_price', 0) if x.get('offer_price', 0) > 0 else x['price'])
    elif sort_opt == 'Price: High to Low':
        foods.sort(key=lambda x: x.get('offer_price', 0) if x.get('offer_price', 0) > 0 else x['price'], reverse=True)
    elif sort_opt == 'Rating':
        foods.sort(key=lambda x: x.get('rating', 0), reverse=True)
    elif sort_opt == 'Preparation Time':
        foods.sort(key=lambda x: x.get('preparation_time', 999))

    return foods


def render_food_card(food, db):
    """Render detailed food card"""
    # Get image URL
    image_url = food.get('image_path') or "https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500"

    # Veg/Non-veg styling
    veg_badge = '🥗 Veg' if food.get('food_type') == 'Veg' else '🍗 Non-Veg'
    veg_color = '#00b894' if food.get('food_type') == 'Veg' else '#d63031'

    # Price display
    if food.get('offer_price', 0) > 0:
        discount = calculate_discount(food['price'], food['offer_price'])
        price_line = f'''
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="color: #ff6b35; font-weight: 700; font-size: 1.3rem;">₹{int(food["offer_price"])}</span>
            <span style="text-decoration: line-through; color: #999; font-size: 0.95rem;">₹{int(food["price"])}</span>
            <span style="background: #00b894; color: white; padding: 3px 8px; border-radius: 6px;
                        font-size: 0.7rem; font-weight: 600;">{discount:.0f}% OFF</span>
        </div>
        '''
    else:
        price_line = f'<span style="color: #ff6b35; font-weight: 700; font-size: 1.3rem;">₹{int(food["price"])}</span>'

    # Badges
    badges = []
    if food.get('today_special'):
        badges.append('<span style="background: linear-gradient(135deg, #ff6b35, #e55a2b); color: white; padding: 5px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; display: inline-block; margin-right: 5px;">🔥 Today\'s Special</span>')
    if food.get('featured'):
        badges.append('<span style="background: #ffc107; color: #2d3436; padding: 5px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; display: inline-block; margin-right: 5px;">⭐ Featured</span>')

    badge_html = ''.join(badges)

    # Availability status
    if food.get('availability', 1) == 1:
        if food.get('quantity_available', 0) > 10:
            avail_status = '<span style="color: #00b894; font-size: 0.85rem;">✓ In Stock</span>'
        else:
            avail_status = f'<span style="color: #e17055; font-size: 0.85rem;">⚠ Only {food.get("quantity_available", 0)} left</span>'
    else:
        avail_status = '<span style="color: #d63031; font-size: 0.85rem;">✗ Unavailable</span>'

    # Card HTML
    card_html = f'''
    <div style="border-radius: 20px; overflow: hidden; background: white;
                box-shadow: 0 5px 25px rgba(0,0,0,0.08); margin-bottom: 1.5rem;
                transition: all 0.3s ease; border: 1px solid #f0f0f0;">
        <!-- Image Section -->
        <div style="position: relative; height: 180px; overflow: hidden;">
            <img src="{image_url}" style="width: 100%; height: 100%; object-fit: cover;">
            <span style="position: absolute; top: 12px; left: 12px; background: {veg_color};
                         color: white; padding: 6px 12px; border-radius: 8px;
                         font-size: 0.8rem; font-weight: 500;">
                {veg_badge}
            </span>
            <div style="position: absolute; top: 12px; right: 12px;">
                {badge_html}
            </div>
        </div>

        <!-- Content Section -->
        <div style="padding: 1.25rem;">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 0.5rem;">
                <h4 style="margin: 0; font-size: 1.1rem; color: #2d3436;">
                    {food.get('name', 'Food Item')}
                </h4>
                <span style="background: #fff3cd; color: #856404; padding: 4px 10px;
                            border-radius: 8px; font-size: 0.75rem; font-weight: 500;">
                    {get_category_icon(food.get('category', ''))} {food.get('category', 'Main Course')}
                </span>
            </div>

            <p style="margin: 0 0 1rem 0; font-size: 0.9rem; color: #636e72;
                      line-height: 1.5; min-height: 45px;">
                {truncate_text(food.get('description', ''), 100)}
            </p>

            <!-- Price and Rating Row -->
            <div style="display: flex; justify-content: space-between; align-items: center;
                        margin-bottom: 0.75rem;">
                <div>{price_line}</div>
                <div style="display: flex; align-items: center; gap: 4px;">
                    <span style="color: #ffc107;">⭐</span>
                    <span style="font-weight: 600; color: #2d3436;">{float(food.get('rating', 4.0)):.1f}</span>
                </div>
            </div>

            <!-- Info Row -->
            <div style="display: flex; justify-content: space-between; align-items: center;
                        padding-top: 0.75rem; border-top: 1px solid #f0f0f0;">
                <div style="display: flex; align-items: center; gap: 4px; color: #636e72;
                            font-size: 0.85rem;">
                    <span>⏱️</span>
                    <span>{food.get('preparation_time', 30)} mins</span>
                </div>
                <div>{avail_status}</div>
            </div>
        </div>
    </div>
    '''

    st.markdown(card_html, unsafe_allow_html=True)

    # Add to cart section
    if food.get('availability', 1) == 1 and food.get('quantity_available', 0) > 0:
        col1, col2 = st.columns([2, 1])

        with col1:
            # Quantity selector
            qty_key = f"qty_{food['id']}"
            if qty_key not in st.session_state:
                st.session_state[qty_key] = 1

            qty = st.number_input(
                "Qty",
                min_value=1,
                max_value=min(10, food.get('quantity_available', 10)),
                value=st.session_state[qty_key],
                key=f"qty_input_{food['id']}"
            )
            st.session_state[qty_key] = qty

        with col2:
            if st.button(
                f"{ICONS['add']} Add",
                key=f"menu_add_{food['id']}",
                use_container_width=True,
                type="primary"
            ):
                add_to_cart(food, qty)
                st.toast(f"Added {qty}x {food['name']} to cart! 🛒", icon="✅")

    else:
        st.button("Out of Stock", disabled=True, use_container_width=True)

    # Favorite button
    col1, col2 = st.columns(2)
    with col1:
        if st.button(f"{ICONS['heart']} Favorite", key=f"fav_{food['id']}", use_container_width=True):
            customer_phone = st.session_state.get('customer_phone', '')
            if customer_phone:
                db.add_to_favorites(customer_phone, food['id'])
                st.toast("Added to favorites! ❤️")
            else:
                st.warning("Please login to add favorites")


def render_category_section(db, category):
    """Render a category section with items"""
    foods = db.get_foods_by_category(category)

    if not foods:
        return

    st.markdown(f"""
    <div style="margin: 2rem 0;">
        <h3 style="color: #2d3436; margin-bottom: 1.5rem;">
            {get_category_icon(category)} {category}
        </h3>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(4)
    for idx, food in enumerate(foods[:8]):
        with cols[idx % 4]:
            render_food_card(food, db)


if __name__ == "__main__":
    render()
