"""
Admin Module for Home Food Ordering Application
Handles admin dashboard, food management, order management, and settings.
All settings are editable from Streamlit without requiring code changes.
"""

import streamlit as st
from streamlit_option_menu import option_menu
from typing import Optional, Dict, List, Any
from database import Database
from auth import AuthManager, admin_auth_ui
from utils import (
    ICONS, format_price, truncate_text, get_star_rating,
    save_uploaded_image, format_time, format_price,
    calculate_discount, get_formatted_date
)
import os
from datetime import datetime
import json


class AdminDashboard:
    """Admin dashboard with statistics and overview"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def render_dashboard(self):
        """Render admin dashboard"""
        st.title(f"{ICONS['admin']} Admin Dashboard")

        # Get stats
        stats = self._get_dashboard_stats()

        # Stats cards
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            self._render_stat_card(
                "Today's Orders",
                stats['today_orders'],
                "🛒",
                "#00b894"
            )

        with col2:
            self._render_stat_card(
                "Today's Revenue",
                format_price(stats['today_revenue']),
                "💵",
                "#ff6b35"
            )

        with col3:
            self._render_stat_card(
                "Pending Orders",
                stats['pending_orders'],
                "⏳",
                "#fdcb6e"
            )

        with col4:
            self._render_stat_card(
                "Monthly Revenue",
                format_price(stats['monthly_revenue']),
                "📈",
                "#0984e3"
            )

        st.divider()

        # Quick actions row
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"{ICONS['add']} Add New Food", use_container_width=True):
                st.session_state['admin_page'] = 'food_management'
                st.session_state['show_add_food'] = True
                st.rerun()
        with col2:
            if st.button(f"{ICONS['food']} View Orders", use_container_width=True):
                st.session_state['admin_page'] = 'order_management'
                st.rerun()
        with col3:
            if st.button(f"{ICONS['settings']} Settings", use_container_width=True):
                st.session_state['admin_page'] = 'settings'
                st.rerun()

        st.divider()

        # Recent orders
        col1, col2 = st.columns([2, 1])

        with col1:
            self._render_recent_orders()

        with col2:
            self._render_popular_items()

    def _get_dashboard_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics"""
        return self.db.get_dashboard_stats()

    def _render_stat_card(self, title: str, value, icon: str, color: str):
        """Render a statistics card"""
        st.markdown(f'''
        <div style="background: linear-gradient(135deg, {color}15, {color}25);
                    padding: 1.5rem; border-radius: 16px; border-left: 4px solid {color};
                    margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <p style="color: #666; margin: 0; font-size: 0.9rem;">{title}</p>
                    <h2 style="color: #2d3436; margin: 0.5rem 0 0 0; font-size: 1.75rem;">
                        {value}
                    </h2>
                </div>
                <span style="font-size: 2.5rem;">{icon}</span>
            </div>
        </div>
        ''', unsafe_allow_html=True)

    def _render_recent_orders(self):
        """Render recent orders table"""
        st.subheader(f"{ICONS['food']} Recent Orders")

        orders = self.db.get_recent_orders(5)

        if not orders:
            st.info("No recent orders")
            return

        for order in orders:
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
                with col1:
                    st.write(f"**{order['order_id']}**")
                    st.caption(order['customer_name'])
                with col2:
                    st.write(format_price(order['grand_total']))
                    st.caption(get_formatted_date(order['created_at'], '%d %b, %H:%M'))
                with col3:
                    status_color = self._get_status_color(order['order_status'])
                    st.markdown(
                        f'<span style="background: {status_color}20; color: {status_color}; '
                        f'padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.75rem;">'
                        f'{order["order_status"]}</span>',
                        unsafe_allow_html=True
                    )
                with col4:
                    if st.button("View", key=f"view_{order['order_id']}", use_container_width=True):
                        st.session_state['view_order_id'] = order['order_id']
                        st.session_state['admin_page'] = 'order_management'
                        st.rerun()
                st.divider()

    def _render_popular_items(self):
        """Render popular items"""
        st.subheader(f"{ICONS['fire']} Popular Items")

        items = self.db.get_popular_items_stats(5)

        if not items:
            st.info("No data available")
            return

        for idx, item in enumerate(items, 1):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"{idx}. **{item['name']}**")
            with col2:
                st.write(f"{item['order_count']} orders")

    def _get_status_color(self, status: str) -> str:
        """Get color for order status"""
        colors = {
            'Order Received': '#74b9ff',
            'Preparing': '#fdcb6e',
            'Ready': '#00cec9',
            'Out for Delivery': '#a29bfe',
            'Delivered': '#00b894',
            'Cancelled': '#d63031'
        }
        return colors.get(status, '#636e72')


class FoodManagement:
    """Food management for admin"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def render_food_management(self):
        """Render food management page"""
        st.title(f"{ICONS['food']} Food Management")

        # Action buttons
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button(f"{ICONS['add']} Add New Food", use_container_width=True, type="primary"):
                st.session_state['show_add_food'] = True

        with col2:
            if st.button(f"{ICONS['refresh']} Refresh", use_container_width=True):
                st.session_state['show_add_food'] = False
                st.rerun()

        st.divider()

        # Show add food form or food list
        if st.session_state.get('show_add_food', False):
            self._render_add_food_form()
        else:
            self._render_food_list()

    def _render_add_food_form(self, food_id: int = None):
        """Render add/edit food form"""
        if food_id:
            st.subheader(f"{ICONS['edit']} Edit Food")
            food = self.db.get_food_by_id(food_id)
            name_default = food['name']
            desc_default = food['description'] or ''
            price_default = food['price']
            offer_default = food['offer_price'] or 0
            category_default = food['category']
            type_default = food['food_type']
            available_default = bool(food['availability'])
            qty_default = food['quantity_available']
            prep_time_default = food['preparation_time']
            rating_default = food['rating']
            featured_default = bool(food['featured'])
            special_default = bool(food['today_special'])
        else:
            st.subheader(f"{ICONS['add']} Add New Food")
            food = None
            name_default = ''
            desc_default = ''
            price_default = 0.0
            offer_default = 0.0
            category_default = 'Main Course'
            type_default = 'Veg'
            available_default = True
            qty_default = 100
            prep_time_default = 30
            rating_default = 4.0
            featured_default = False
            special_default = False

        with st.form("add_food_form", clear_on_submit=True):
            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input(
                    "Food Name *",
                    value=name_default,
                    placeholder="e.g., Butter Chicken"
                )
                description = st.text_area(
                    "Description",
                    value=desc_default,
                    placeholder="Describe the dish...",
                    height=100
                )
                price = st.number_input(
                    "Price *",
                    min_value=0.0,
                    value=float(price_default),
                    step=10.0
                )
                offer_price = st.number_input(
                    "Offer Price (leave 0 for no offer)",
                    min_value=0.0,
                    value=float(offer_default),
                    step=10.0
                )

            with col2:
                category = st.selectbox(
                    "Category",
                    ['Main Course', 'Starters', 'Breakfast', 'Lunch', 'Dinner',
                     'Snacks', 'Dessert', 'Beverages', 'Soups', 'Salads', 'Sides'],
                    index=['Main Course', 'Starters', 'Breakfast', 'Lunch', 'Dinner',
                           'Snacks', 'Dessert', 'Beverages', 'Soups', 'Salads', 'Sides'].index(category_default)
                )
                food_type = st.radio(
                    "Food Type",
                    ['Veg', 'Non Veg'],
                    index=0 if type_default == 'Veg' else 1
                )
                prep_time = st.number_input(
                    "Preparation Time (mins)",
                    min_value=5,
                    max_value=180,
                    value=int(prep_time_default)
                )
                quantity_available = st.number_input(
                    "Available Quantity",
                    min_value=0,
                    max_value=1000,
                    value=int(qty_default)
                )

            col3, col4 = st.columns(2)
            with col3:
                rating = st.slider(
                    "Rating",
                    min_value=1.0,
                    max_value=5.0,
                    value=float(rating_default),
                    step=0.1
                )
            with col4:
                availability = st.checkbox("Available for Order", available_default)
                featured = st.checkbox("Featured Item", featured_default)
                today_special = st.checkbox("Today's Special", special_default)

            # Image upload
            st.subheader("Food Image")
            uploaded_file = st.file_uploader(
                "Upload Food Image",
                type=['jpg', 'jpeg', 'png', 'webp']
            )

            if uploaded_file:
                st.image(uploaded_file, caption="Preview", width=200)

            col1, col2, col3 = st.columns([1, 1, 1])
            with col1:
                submitted = st.form_submit_button("Save Food", use_container_width=True, type="primary")

            with col2:
                if food_id:
                    if st.form_submit_button("Cancel", use_container_width=True):
                        st.session_state['edit_food_id'] = None
                        st.session_state['show_add_food'] = False
                        st.rerun()

            if submitted:
                if not name or price <= 0:
                    st.error("Please fill in all required fields")
                else:
                    # Handle image upload
                    image_path = food.get('image_path', '') if food else ''
                    if uploaded_file:
                        save_path = f"food_images/{name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
                        if save_uploaded_image(uploaded_file, save_path):
                            image_path = save_path

                    food_data = {
                        'name': name,
                        'description': description,
                        'price': price,
                        'offer_price': offer_price if offer_price < price else 0,
                        'image_path': image_path,
                        'category': category,
                        'food_type': food_type,
                        'availability': 1 if availability else 0,
                        'quantity_available': quantity_available,
                        'preparation_time': prep_time,
                        'rating': rating,
                        'featured': 1 if featured else 0,
                        'today_special': 1 if today_special else 0
                    }

                    if food_id:
                        if self.db.update_food(food_id, food_data):
                            st.success("Food updated successfully!")
                            st.session_state['edit_food_id'] = None
                            st.session_state['show_add_food'] = False
                            st.rerun()
                    else:
                        food_id = self.db.add_food(food_data)
                        st.success(f"Food added successfully! ID: {food_id}")
                        st.session_state['show_add_food'] = False
                        st.rerun()

    def _render_food_list(self):
        """Render food items list with actions"""
        # Search and filter
        col1, col2, col3 = st.columns([3, 2, 1])
        with col1:
            search = st.text_input(f"{ICONS['search']} Search Foods", placeholder="Search by name...")
        with col2:
            category_filter = st.selectbox(
                "Filter by Category",
                ['All', 'Main Course', 'Starters', 'Breakfast', 'Lunch', 'Dinner',
                 'Snacks', 'Dessert', 'Beverages', 'Soups', 'Salads', 'Sides']
            )
        with col3:
            status_filter = st.selectbox("Status", ['All', 'Available', 'Unavailable'])

        # Get foods
        foods = self.db.get_all_foods()

        # Apply filters
        if search:
            foods = [f for f in foods if search.lower() in f['name'].lower()]

        if category_filter != 'All':
            foods = [f for f in foods if f['category'] == category_filter]

        if status_filter == 'Available':
            foods = [f for f in foods if f['availability'] == 1]
        elif status_filter == 'Unavailable':
            foods = [f for f in foods if f['availability'] == 0]

        st.caption(f"Showing {len(foods)} items")

        # Display foods in grid
        for food in foods:
            with st.expander(f"**{food['name']}** - {format_price(food['price'])}"):
                col1, col2, col3 = st.columns([2, 3, 1])

                with col1:
                    if food.get('image_path') and os.path.exists(food['image_path']):
                        st.image(food['image_path'], width=150)
                    else:
                        st.markdown('<div style="width:150px; height:100px; background:#f0f0f0; border-radius:12px; display:flex; align-items:center; justify-content:center; color:#999;">No Image</div>', unsafe_allow_html=True)

                with col2:
                    st.write(f"**Category:** {food['category']}")
                    st.write(f"**Type:** {food['food_type']}")
                    st.write(f"**Rating:** {get_star_rating(food['rating'])} {food['rating']}")
                    if food['offer_price'] > 0:
                        discount = calculate_discount(food['price'], food['offer_price'])
                        st.write(f"**Offer Price:** {format_price(food['offer_price')} ({discount:.0f}% off)")
                    st.write(f"**Preparation:** {food['preparation_time']} mins")
                    st.write(f"**Available:** {food['quantity_available']} units")

                    # Status badges
                    badges = []
                    if food['availability'] == 1:
                        badges.append('<span style="background:#00b89420; color:#00b894; padding:0.25rem 0.5rem; border-radius:4px; font-size:0.75rem; margin-right:0.25rem;">Available</span>')
                    else:
                        badges.append('<span style="background:#d6303120; color:#d63031; padding:0.25rem 0.5rem; border-radius:4px; font-size:0.75rem; margin-right:0.25rem;">Unavailable</span>')
                    if food['featured']:
                        badges.append('<span style="background:#ff6b3520; color:#ff6b35; padding:0.25rem 0.5rem; border-radius:4px; font-size:0.75rem; margin-right:0.25rem;">Featured</span>')
                    if food['today_special']:
                        badges.append('<span style="background:#00cec920; color:#00cec9; padding:0.25rem 0.5rem; border-radius:4px; font-size:0.75rem;">Special</span>')

                    st.markdown(''.join(badges), unsafe_allow_html=True)

                with col3:
                    if st.button(f"{ICONS['edit']} Edit", key=f"edit_{food['id']}", use_container_width=True):
                        st.session_state['edit_food_id'] = food['id']
                        st.session_state['show_add_food'] = True
                        st.rerun()

                    if st.button(f"{ICONS['delete']} Delete", key=f"delete_{food['id']}", use_container_width=True):
                        if self.db.delete_food(food['id']):
                            st.success("Food deleted")
                            st.rerun()

                    # Toggle availability
                    toggle_text = "Disable" if food['availability'] == 1 else "Enable"
                    if st.button(toggle_text, key=f"toggle_{food['id']}", use_container_width=True):
                        new_availability = 0 if food['availability'] == 1 else 1
                        self.db.update_food(food['id'], {'availability': new_availability})
                        st.rerun()


class OrderManagement:
    """Order management for admin"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def render_order_management(self):
        """Render order management page"""
        st.title(f"{ICONS['food']} Order Management")

        # Filters
        col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                ['All', 'Order Received', 'Preparing', 'Ready', 'Out for Delivery', 'Delivered', 'Cancelled']
            )
        with col2:
            payment_filter = st.selectbox(
                "Payment Status",
                ['All', 'Pending', 'Completed', 'Failed']
            )
        with col3:
            order_search = st.text_input("Search Order ID", placeholder="Search...")
        with col4:
            if st.button(f"{ICONS['refresh']} Refresh", use_container_width=True):
                st.rerun()

        st.divider()

        # Get orders
        orders = self.db.get_all_orders(status_filter)

        # Apply payment filter
        if payment_filter != 'All':
            orders = [o for o in orders if o['payment_status'] == payment_filter]

        # Apply search
        if order_search:
            orders = [o for o in orders if order_search.upper() in o['order_id'].upper()]

        st.caption(f"Showing {len(orders)} orders")

        # Display orders
        for order in orders:
            self._render_order_card(order)

    def _render_order_card(self, order: Dict):
        """Render individual order card"""
        order_id = order['order_id']

        with st.expander(
            f"**{order_id}** | {order['customer_name']} | {format_price(order['grand_total'])} | {order['order_status']}",
            expanded=(st.session_state.get('view_order_id') == order_id)
        ):
            col1, col2 = st.columns([2, 1])

            with col1:
                st.subheader("Order Details")
                st.write(f"**Customer:** {order['customer_name']}")
                st.write(f"**Phone:** {order['customer_phone']}")
                st.write(f"**Address:** {order['delivery_address']}")
                if order.get('landmark'):
                    st.write(f"**Landmark:** {order['landmark']}")
                st.write(f"**Pincode:** {order['pincode']}")
                if order.get('delivery_instructions'):
                    st.write(f"**Instructions:** {order['delivery_instructions']}")

                st.divider()

                # Items
                st.subheader("Items")
                items = order.get('items', [])
                for item in items:
                    st.write(f"• {item['name']} x {item['quantity']} - {format_price(item['price'] * item['quantity'])}")

                st.divider()

                # Payment info
                st.subheader("Payment")
                st.write(f"**Method:** {order['payment_method']}")
                st.write(f"**Status:** {order['payment_status']}")
                st.write(f"**Subtotal:** {format_price(order['subtotal'])}")
                if order.get('discount', 0) > 0:
                    st.write(f"**Discount:** -{format_price(order['discount'])}")
                st.write(f"**GST:** {format_price(order['gst'])}")
                st.write(f"**Delivery:** {format_price(order['delivery_charges'])}")
                st.write(f"**Grand Total:** {format_price(order['grand_total'])}")

            with col2:
                st.subheader("Actions")

                # Status update
                st.write("**Update Status:**")
                statuses = ['Order Received', 'Preparing', 'Ready', 'Picked Up', 'Out for Delivery', 'Delivered', 'Cancelled']

                new_status = st.selectbox(
                    "Select Status",
                    statuses,
                    index=statuses.index(order['order_status']) if order['order_status'] in statuses else 0,
                    key=f"status_{order_id}"
                )

                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("Update Status", key=f"update_{order_id}", use_container_width=True):
                        if self.db.update_order_status(order_id, new_status):
                            st.success("Status updated!")
                            st.rerun()

                with col_b:
                    if new_status == "Cancelled":
                        if st.button("Reject Order", key=f"reject_{order_id}", use_container_width=True, type="primary"):
                            self.db.update_order_status(order_id, "Rejected")
                            self._add_order_history(order_id, "Rejected", "Cancelled by admin")
                            st.rerun()

                st.divider()

                # Payment update
                st.write("**Payment Status:**")
                payment_states = ['Pending', 'Completed', 'Failed', 'Refunded']
                new_payment = st.selectbox(
                    "Select Payment Status",
                    payment_states,
                    index=payment_states.index(order['payment_status']) if order['payment_status'] in payment_states else 0,
                    key=f"payment_{order_id}"
                )

                if st.button("Update Payment", key=f"pay_update_{order_id}", use_container_width=True):
                    if self.db.update_payment_status(order_id, new_payment):
                        st.success("Payment status updated!")
                        st.rerun()

                st.divider()

                # Order history
                st.write("**Timeline:**")
                self._render_order_timeline(order_id)

                st.divider()

                # Order time
                st.caption(f"Ordered: {get_formatted_date(order['created_at'])}")

    def _render_order_timeline(self, order_id: str):
        """Render order status timeline"""
        statuses = ['Order Received', 'Preparing', 'Ready', 'Out for Delivery', 'Delivered']
        order = self.db.get_order_by_id(order_id)

        if not order:
            return

        current_status = order['order_status']

        for status in statuses:
            is_current = status == current_status
            is_passed = statuses.index(status) < statuses.index(current_status) if current_status in statuses else False

            icon = "✅" if is_passed or is_current else "○"
            color = "#ff6b35" if is_current else("#636e72" if is_passed else "#dfe6e9")

            st.markdown(f"""
            <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                <span style="color: {color}; font-size: 1rem; margin-right: 0.5rem;">{icon}</span>
                <span style="color: {'#ff6b35' if is_current else '#636e72'}; font-size: 0.85rem;">
                    {status}
                </span>
            </div>
            """, unsafe_allow_html=True)


class AdminSettings:
    """Admin settings management"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def render_settings(self):
        """Render settings page"""
        st.title(f"{ICONS['settings']} Business Settings")

        settings = self.db.get_all_settings()

        tabs = st.tabs([
            "Business Info",
            "Contact Details",
            "Delivery Settings",
            "Payment Settings",
            "Timings",
            "Appearance"
        ])

        with tabs[0]:
            self._render_business_info(settings)

        with tabs[1]:
            self._render_contact_details(settings)

        with tabs[2]:
            self._render_delivery_settings(settings)

        with tabs[3]:
            self._render_payment_settings(settings)

        with tabs[4]:
            self._render_timing_settings(settings)

        with tabs[5]:
            self._render_appearance_settings(settings)

    def _render_business_info(self, settings: Dict):
        """Render business information settings"""
        st.subheader("Business Information")

        with st.form("business_info_form"):
            name = st.text_input(
                "Business Name",
                value=settings.get('business_name', 'Home Kitchen')
            )

            tagline = st.text_input(
                "Business Tagline",
                value=settings.get('business_tagline', 'Delicious Home-Cooked Food')
            )

            address = st.text_area(
                "Business Address",
                value=settings.get('business_address', '')
            )

            email = st.text_input(
                "Business Email",
                value=settings.get('business_email', '')
            )

            about = st.text_area(
                "About Business",
                value=settings.get('about_business', ''),
                height=100
            )

            # Logo upload
            st.subheader("Business Logo")
            logo_file = st.file_uploader("Upload Logo", type=['png', 'jpg', 'jpeg'])
            if logo_file:
                st.image(logo_file, width=200)

            # Banner upload
            st.subheader("Banner Image")
            banner_file = st.file_uploader("Upload Banner", type=['png', 'jpg', 'jpeg'])
            if banner_file:
                st.image(banner_file, width=400)

            if st.form_submit_button("Save Business Info", type="primary"):
                updates = {
                    'business_name': name,
                    'business_tagline': tagline,
                    'business_address': address,
                    'business_email': email,
                    'about_business': about
                }

                # Handle logo upload
                if logo_file:
                    logo_path = f"assets/logo.{logo_file.name.split('.')[-1]}"
                    if save_uploaded_image(logo_file, logo_path):
                        updates['logo_path'] = logo_path

                # Handle banner upload
                if banner_file:
                    banner_path = f"assets/banner.{banner_file.name.split('.')[-1]}"
                    if save_uploaded_image(banner_file, banner_path):
                        updates['banner_path'] = banner_path

                self.db.update_settings(updates)
                st.success("Business info saved successfully!")

    def _render_contact_details(self, settings: Dict):
        """Render contact details settings"""
        st.subheader("Contact Details")

        with st.form("contact_form"):
            phone = st.text_input(
                "Phone Number",
                value=settings.get('phone_number', '')
            )

            whatsapp = st.text_input(
                "WhatsApp Number",
                value=settings.get('whatsapp_number', '')
            )

            instagram = st.text_input(
                "Instagram Link",
                value=settings.get('instagram_link', '')
            )

            facebook = st.text_input(
                "Facebook Link",
                value=settings.get('facebook_link', '')
            )

            if st.form_submit_button("Save Contact Details", type="primary"):
                updates = {
                    'phone_number': phone,
                    'whatsapp_number': whatsapp,
                    'instagram_link': instagram,
                    'facebook_link': facebook
                }
                self.db.update_settings(updates)
                st.success("Contact details saved successfully!")

    def _render_delivery_settings(self, settings: Dict):
        """Render delivery settings"""
        st.subheader("Delivery Settings")

        with st.form("delivery_form"):
            charges = st.number_input(
                "Delivery Charges",
                min_value=0,
                value=float(settings.get('delivery_charges', 30))
            )

            free_above = st.number_input(
                "Free Delivery Above",
                min_value=0,
                value=float(settings.get('free_delivery_above', 500))
            )

            min_order = st.number_input(
                "Minimum Order Amount",
                min_value=0,
                value=float(settings.get('minimum_order_amount', 100))
            )

            areas = st.text_area(
                "Delivery Areas (comma separated)",
                value=settings.get('delivery_areas', 'Downtown,Westside')
            )

            max_distance = st.number_input(
                "Max Delivery Distance (km)",
                min_value=1,
                max_value=50,
                value=int(settings.get('max_delivery_distance', 10))
            )

            est_time = st.number_input(
                "Estimated Delivery Time (mins)",
                min_value=15,
                max_value=120,
                value=int(settings.get('estimated_delivery_time', 45))
            )

            if st.form_submit_button("Save Delivery Settings", type="primary"):
                updates = {
                    'delivery_charges': str(charges),
                    'free_delivery_above': str(free_above),
                    'minimum_order_amount': str(min_order),
                    'delivery_areas': areas,
                    'max_delivery_distance': str(max_distance),
                    'estimated_delivery_time': str(est_time)
                }
                self.db.update_settings(updates)
                st.success("Delivery settings saved successfully!")

    def _render_payment_settings(self, settings: Dict):
        """Render payment settings"""
        st.subheader("Payment Settings")

        with st.form("payment_form"):
            upi_id = st.text_input(
                "UPI ID for QR Payment",
                value=settings.get('upi_id', ''),
                placeholder="e.g., homekitchen@upi"
            )

            gst = st.number_input(
                "GST Percentage",
                min_value=0.0,
                max_value=30.0,
                value=float(settings.get('gst_percentage', 5.0)),
                step=0.5
            )

            service_charge = st.number_input(
                "Service Charge",
                min_value=0.0,
                value=float(settings.get('service_charge', 0))
            )

            packing = st.number_input(
                "Packing Charges",
                min_value=0.0,
                value=float(settings.get('packing_charges', 0))
            )

            currency = st.text_input(
                "Currency Symbol",
                value=settings.get('currency_symbol', '₹'),
                max_chars=3
            )

            if st.form_submit_button("Save Payment Settings", type="primary"):
                updates = {
                    'upi_id': upi_id,
                    'gst_percentage': str(gst),
                    'service_charge': str(service_charge),
                    'packing_charges': str(packing),
                    'currency_symbol': currency
                }
                self.db.update_settings(updates)
                st.success("Payment settings saved successfully!")

    def _render_timing_settings(self, settings: Dict):
        """Render timing settings"""
        st.subheader("Operating Hours")

        with st.form("timing_form"):
            opening = st.text_input(
                "Opening Time (24hr format)",
                value=settings.get('opening_time', '09:00'),
                placeholder="e.g., 09:00"
            )

            closing = st.text_input(
                "Closing Time (24hr format)",
                value=settings.get('closing_time', '22:00'),
                placeholder="e.g., 22:00"
            )

            st.info(f"Current hours: {format_time(opening)} to {format_time(closing)}")

            if st.form_submit_button("Save Timing Settings", type="primary"):
                updates = {
                    'opening_time': opening,
                    'closing_time': closing
                }
                self.db.update_settings(updates)
                st.success("Timing settings saved successfully!")

    def _render_appearance_settings(self, settings: Dict):
        """Render appearance settings"""
        st.subheader("Appearance Settings")

        with st.form("appearance_form"):
            theme = st.selectbox(
                "Theme Mode",
                ['light', 'dark'],
                index=0 if settings.get('theme_mode', 'light') == 'light' else 1
            )

            if st.form_submit_button("Save Appearance Settings", type="primary"):
                updates = {
                    'theme_mode': theme
                }
                self.db.update_settings(updates)
                st.success("Appearance settings saved successfully!")


class AdminPanel:
    """Main admin panel controller"""

    def __init__(self, db: Database = None):
        self.db = db or Database()
        self.auth = AuthManager(self.db)
        self.dashboard = AdminDashboard(self.db)
        self.food_mgmt = FoodManagement(self.db)
        self.order_mgmt = OrderManagement(self.db)
        self.settings = AdminSettings(self.db)

    def render(self):
        """Render admin panel"""
        # Check authentication
        if not self.auth.is_admin_logged_in():
            self._render_login()
            return

        # Sidebar navigation
        self._render_sidebar()

        # Main content based on selected page
        page = st.session_state.get('admin_page', 'dashboard')

        if page == 'dashboard':
            self.dashboard.render_dashboard()
        elif page == 'food_management':
            self.food_mgmt.render_food_management()
        elif page == 'order_management':
            self.order_mgmt.render_order_management()
        elif page == 'settings':
            self.settings.render_settings()
        elif page == 'coupons':
            self._render_coupons()
        elif page == 'reviews':
            self._render_reviews()
        elif page == 'customers':
            self._render_customers()

    def _render_login(self):
        """Render login page"""
        st.title(f"{ICONS['admin']} Admin Login")

        with st.form("admin_login"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")

            if st.form_submit_button("Login", type="primary"):
                if self.auth.admin_login(username, password):
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")

        st.caption("Default: admin / admin123")

    def _render_sidebar(self):
        """Render admin sidebar"""
        with st.sidebar:
            st.title("Admin Panel")

            selected = option_menu(
                menu_title=None,
                options=[
                    'Dashboard',
                    'Food Management',
                    'Order Management',
                    'Coupons',
                    'Reviews',
                    'Customers',
                    'Settings',
                    'Logout'
                ],
                icons=[
                    'speedometer2',
                    'bag-plus',
                    'list-check',
                    'ticket-perforated',
                    'star',
                    'people',
                    'gear',
                    'box-arrow-right'
                ],
                menu_icon="cast",
                default_index=0,
                styles={
                    "container": {"padding": "0"},
                    "icon": {"color": "#ff6b35", "font-size": "18px"},
                    "nav-link": {
                        "font-size": "14px",
                        "text-align": "left",
                        "margin": "5px 0",
                        "padding": "10px",
                        "border-radius": "10px",
                    },
                    "nav-link-selected": {
                        "background-color": "#ff6b35",
                        "color": "white"
                    }
                }
            )

            page_map = {
                'Dashboard': 'dashboard',
                'Food Management': 'food_management',
                'Order Management': 'order_management',
                'Coupons': 'coupons',
                'Reviews': 'reviews',
                'Customers': 'customers',
                'Settings': 'settings'
            }

            if selected == 'Logout':
                self.auth.admin_logout()
                st.success("Logged out successfully")
                st.rerun()
            elif selected in page_map:
                st.session_state['admin_page'] = page_map[selected]

            # Show quick stats
            st.divider()
            st.subheader("Quick Stats")
            stats = self.db.get_dashboard_stats()
            st.metric("Today's Orders", stats['today_orders'])
            st.metric("Pending", stats['pending_orders'])

    def _render_coupons(self):
        """Render coupons management"""
        st.title(f"{ICONS['offer']} Coupon Management")

        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("Add New Coupon")
            with st.form("add_coupon"):
                code = st.text_input("Coupon Code", placeholder="e.g., SAVE20")
                discount_type = st.selectbox("Discount Type", ['percentage', 'fixed'])
                discount_value = st.number_input("Discount Value", min_value=0)
                min_order = st.number_input("Min Order Amount", min_value=0)
                max_discount = st.number_input("Max Discount (for percentage)", min_value=0)
                usage_limit = st.number_input("Usage Limit", min_value=0, value=100)
                valid_until = st.date_input("Valid Until", value=None)
                is_active = st.checkbox("Active", value=True)

                if st.form_submit_button("Create Coupon", type="primary"):
                    if not code:
                        st.error("Please enter coupon code")
                    else:
                        coupon_data = {
                            'code': code.upper(),
                            'discount_type': discount_type,
                            'discount_value': discount_value,
                            'min_order_amount': min_order,
                            'max_discount': max_discount,
                            'usage_limit': usage_limit,
                            'valid_until': str(valid_until) if valid_until else None,
                            'is_active': is_active and 1 or 0
                        }
                        self.db.add_coupon(coupon_data)
                        st.success("Coupon created successfully!")

        with col2:
            st.subheader("Existing Coupons")
            coupons = self.db.get_all_coupons()

            for coupon in coupons:
                with st.expander(f"**{coupon['code']}** - {coupon['discount_value']}{'%' if coupon['discount_type'] == 'percentage' else '₹'} off"):
                    st.write(f"Type: {coupon['discount_type']}")
                    st.write(f"Min Order: ₹{coupon['min_order_amount']}")
                    st.write(f"Used: {coupon['used_count']}/{coupon['usage_limit']}")
                    st.write(f"Valid Until: {coupon.get('valid_until', 'No limit')}")
                    status = "Active" if coupon['is_active'] else "Inactive"
                    st.write(f"Status: {status}")

    def _render_reviews(self):
        """Render reviews management"""
        st.title(f"{ICONS['star']} Customer Reviews")

        reviews = self.db.get_recent_reviews(20)

        if not reviews:
            st.info("No reviews yet")
            return

        for review in reviews:
            with st.container():
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**{review['customer_name']}**")
                    st.write(f"{review['review_text']}")
                with col2:
                    st.write(f"{get_star_rating(review['rating'])}")
                    st.caption(get_formatted_date(review['created_at'], '%d %b'))
                st.divider()

    def _render_customers(self):
        """Render customers list"""
        st.title(f"{ICONS['contact']} Customers")

        # Get customers (you would need to add this query to database)
        st.info("Customer management coming soon")

        # Search customers
        search = st.text_input("Search by phone or name")

        if search:
            # Placeholder for customer search
            st.write("Search results will appear here")


# Initialize admin panel
admin_panel = AdminPanel()
