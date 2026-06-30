"""
Track Order Page for Home Food Ordering Application
Displays order tracking with status timeline and delivery information.
"""

import streamlit as st
from database import Database
from utils import (
    ICONS, format_price, get_formatted_date, get_order_status_color,
    get_order_status_icon
)
from datetime import datetime


# Order status flow
ORDER_STATUSES = [
    'Order Received',
    'Preparing',
    'Ready',
    'Picked Up',
    'Out for Delivery',
    'Delivered'
]


def render():
    """Render the track order page"""
    db = Database()
    settings = db.get_all_settings()

    st.title(f"{ICONS['track']} Track Your Order")

    # Get order ID from session or input
    order_id = st.session_state.get('track_order_id') or get_order_id_input()

    if order_id:
        render_order_tracking(db, order_id, settings)
    else:
        render_order_search(db)


def get_order_id_input():
    """Get order ID from user input"""
    col1, col2 = st.columns([3, 1])

    with col1:
        order_id = st.text_input(
            "Enter Order ID",
            placeholder="e.g., ORD20240115ABC123",
            key="order_id_input"
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        search = st.button("Track", use_container_width=True, type="primary")

    if search and order_id:
        return order_id.upper()

    return None


def render_order_search(db):
    """Render order search by phone number"""
    st.markdown("---")
    st.subheader("Find Your Orders")

    st.markdown("""
    <div style="text-align: center; padding: 3rem; background: #f8f9fa;
                border-radius: 20px; margin: 2rem 0;">
        <div style="font-size: 4rem; margin-bottom: 1rem;"> 🔍</div>
        <h3 style="margin-bottom: 0.5rem;">Enter your Order ID or Phone number</h3>
        <p style="color: #636e72;">Track your order status in real-time</p>
    </div>
    """, unsafe_allow_html=True)

    # Search by phone number
    st.markdown("### Or search by phone number")

    phone = st.text_input(
        "Phone Number",
        placeholder="Enter your 10-digit phone number",
        max_chars=10,
        key="phone_search"
    )

    if st.button("Find Orders", use_container_width=True) and phone:
        orders = db.get_customer_order_history(phone)

        if orders:
            st.success(f"Found {len(orders)} order(s)")

            for order in orders[:5]:  # Show last 5 orders
                with st.expander(f"**{order['order_id']}** - {order['order_status']} - {get_formatted_date(order['created_at'])}"):
                    render_order_summary(order)

                    if st.button("Track This Order", key=f"track_{order['order_id']}"):
                        st.session_state['track_order_id'] = order['order_id']
                        st.rerun()
        else:
            st.warning("No orders found for this phone number")


def render_order_tracking(db, order_id, settings):
    """Render order tracking details"""
    order = db.get_order_by_id(order_id)

    if not order:
        st.error(f"Order {order_id} not found")
        st.info("Please check the Order ID and try again")
        return

    # Order header
    render_order_header(order)

    # Status timeline
    render_status_timeline(order)

    # Order details
    col1, col2 = st.columns([2, 1])

    with col1:
        render_order_details(order, settings)

    with col2:
        render_delivery_info(order, settings)

    # Action buttons
    render_action_buttons(order, settings)


def render_order_header(order):
    """Render order header card"""
    order_id = order['order_id']
    status = order['order_status']
    status_color = get_order_status_color(status)
    status_icon = get_order_status_icon(status)

    st.markdown(f'''
    <div style="background: linear-gradient(135deg, #ff6b35, #e55a2b);
                color: white; border-radius: 20px; padding: 2rem; margin: 1.5rem 0;">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">
            <div>
                <p style="margin: 0; opacity: 0.8; font-size: 0.9rem;">Order ID</p>
                <h2 style="margin: 0.25rem 0 0 0; font-size: 1.5rem;">{order_id}</h2>
                <p style="margin: 0.5rem 0 0 0; opacity: 0.9; font-size: 0.9rem;">
                    {get_formatted_date(order['created_at'])}
                </p>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 3rem; margin-bottom: 0.5rem;">{status_icon}</div>
                <span style="background: rgba(255,255,255,0.2); padding: 8px 20px;
                            border-radius: 30px; font-weight: 500;">
                    {status}
                </span>
            </div>
            <div style="text-align: right;">
                <p style="margin: 0; opacity: 0.8; font-size: 0.9rem;">Total Amount</p>
                <h2 style="margin: 0.25rem 0 0 0; font-size: 1.8rem;">
                    {format_price(order['grand_total'])}
                </h2>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_status_timeline(order):
    """Render order status timeline"""
    st.subheader("Order Status")

    current_status = order['order_status']
    current_idx = ORDER_STATUSES.index(current_status) if current_status in ORDER_STATUSES else 0

    # Horizontal timeline
    cols = st.columns(len(ORDER_STATUSES))

    for idx, status in enumerate(ORDER_STATUSES):
        with cols[idx]:
            is_completed = idx < current_idx
            is_current = idx == current_idx

            if is_completed:
                bg_color = "#00b894"
                text_color = "#00b894"
                icon = "✓"
            elif is_current:
                bg_color = "#ff6b35"
                text_color = "#ff6b35"
                icon = get_order_status_icon(status)
            else:
                bg_color = "#dfe6e9"
                text_color = "#636e72"
                icon = "○"

            st.markdown(f"""
            <div style="text-align: center; padding: 1rem;">
                <div style="width: 50px; height: 50px; border-radius: 50%;
                            background: {bg_color}; color: white;
                            display: inline-flex; align-items: center;
                            justify-content: center; font-size: 1.5rem;"
                     title="{status}">
                    {icon}
                </div>
                <p style="margin: 0.75rem 0 0 0; font-size: 0.75rem; color: {text_color};
                          font-weight: {'600' if is_current else '400'};">
                    {status.split()[0] if len(status.split()) > 1 else status}
                </p>
            </div>
            """, unsafe_allow_html=True)

    # Progress bar
    progress = (current_idx + 1) / len(ORDER_STATUSES)
    st.progress(progress, text=f"{int(progress * 100)}% Complete")


def render_order_details(order, settings):
    """Render order details section"""
    st.subheader("Order Details")

    # Items list
    items = order.get('items', [])

    st.markdown(f"""
    <div style="background: white; border-radius: 16px; padding: 1.5rem;
                box-shadow: 0 2px 10px rgba(0,0,0,0.06); border: 1px solid #f0f0f0;">
        <h4 style="margin-bottom: 1rem; color: #2d3436;">Items Ordered</h4>
    """, unsafe_allow_html=True)

    for item in items:
        item_total = item.get('price', 0) * item.get('quantity', 1)
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; padding: 0.75rem 0;
                    border-bottom: 1px solid #f0f0f0;">
            <div>
                <span style="font-weight: 500; color: #2d3436;">{item.get('name', 'Item')}</span>
                <span style="color: #636e72; font-size: 0.9rem;"> × {item.get('quantity', 1)}</span>
            </div>
            <span style="font-weight: 500; color: #2d3436;">{format_price(item_total)}</span>
        </div>
        """, unsafe_allow_html=True)

    # Payment summary
    st.markdown(f"""
    <div style="margin-top: 1rem; padding-top: 1rem; border-top: 2px dashed #dfe6e9;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
            <span style="color: #636e72;">Subtotal</span>
            <span>{format_price(order.get('subtotal', 0))}</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
            <span style="color: #636e72;">GST</span>
            <span>{format_price(order.get('gst', 0))}</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
            <span style="color: #636e72;">Delivery</span>
            <span>{format_price(order.get('delivery_charges', 0)) if order.get('delivery_charges', 0) > 0 else 'FREE'}</span>
        </div>
        {f'<div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;"><span style="color: #00b894;">Discount</span><span style="color: #00b894;">-{format_price(order.get("discount", 0))}</span></div>' if order.get('discount', 0) > 0 else ''}
        <div style="display: flex; justify-content: space-between; font-weight: 700;
                    font-size: 1.1rem; padding-top: 0.75rem; border-top: 1px solid #2d3436;">
            <span>Total</span>
            <span style="color: #ff6b35;">{format_price(order.get('grand_total', 0))}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Payment info
    payment_method = order.get('payment_method', 'COD')
    payment_status = order.get('payment_status', 'Pending')

    st.markdown(f"""
    <div style="margin-top: 1rem; padding: 1rem; background: {'#d6303115' if payment_status == 'Pending' else '#00b89415'};
                border-radius: 12px; border-left: 3px solid {'#d63031' if payment_status == 'Pending' else '#00b894'};">
        <span style="font-weight: 500; color: #2d3436;">
            💳 {payment_method}
        </span>
        <span style="float: right; color: {'#d63031' if payment_status == 'Pending' else '#00b894'};">
            {payment_status}
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def render_delivery_info(order, settings):
    """Render delivery information section"""
    st.subheader("Delivery Details")

    business_name = settings.get('business_name', 'Home Kitchen')
    phone = settings.get('phone_number', '+91 9876543210')

    # Delivery address
    st.markdown(f"""
    <div style="background: white; border-radius: 16px; padding: 1.5rem;
                box-shadow: 0 2px 10px rgba(0,0,0,0.06); border: 1px solid #f0f0f0;">
        <h4 style="margin-bottom: 1rem; color: #2d3436;">
            {ICONS['location']} Delivery Address
        </h4>
        <p style="margin: 0 0 0.5rem 0; color: #2d3436; font-weight: 500; font-size: 1.1rem;">
            {order.get('customer_name', 'Customer')}
        </p>
        <p style="margin: 0 0 0.5rem 0; color: #636e72;">
            {order.get('delivery_address', 'Not specified')}
        </p>
        {f'<p style="margin: 0 0 0.5rem 0; color: #636e72;">Near: {order.get("landmark", "")}</p>' if order.get('landmark') else ''}
        <p style="margin: 0 0 0.5rem 0; color: #636e72;">
            Pincode: {order.get('pincode', 'N/A')}
        </p>
        <p style="margin: 0; color: #636e72;">
            {ICONS['phone']} {order.get('customer_phone', 'N/A')}
        </p>

        {f'<div style="margin-top: 1rem; padding: 1rem; background: #f8f9fa; border-radius: 12px;"><p style="margin: 0; color: #636e72; font-size: 0.9rem;"><strong>Instructions:</strong> {order.get("delivery_instructions", "None")}</p></div>' if order.get('delivery_instructions') else ''}

    """, unsafe_allow_html=True)

    # Estimated time
    est_time = order.get('estimated_delivery_time', settings.get('estimated_delivery_time', '45 mins'))

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #74b9ff, #0984e3); color: white;
                padding: 1.25rem; border-radius: 16px; margin-top: 1rem;
                text-align: center;">
        <p style="margin: 0; opacity: 0.9; font-size: 0.9rem;">Estimated Delivery</p>
        <h3 style="margin: 0.5rem 0 0 0;">
            {ICONS['timer']} {est_time}
        </h3>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.8; font-size: 0.85rem;">
            May vary based on conditions
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Support info
    st.markdown(f"""
    <div style="background: #fff3cd; padding: 1rem; border-radius: 12px;
                margin-top: 1rem;">
        <p style="margin: 0; color: #856404; font-size: 0.9rem;">
            <strong>Need help?</strong><br>
            Call us: <a href="tel:{phone}">{phone}</a>
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def render_action_buttons(order, settings):
    """Render action buttons"""
    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📞 Call Support", use_container_width=True):
            st.markdown(f"""
            <script>
                window.open('tel:{settings.get('phone_number', '+91 9876543210')}', '_blank');
            </script>
            """, unsafe_allow_html=True)

    with col2:
        whatsapp = settings.get('whatsapp_number', '')
        if whatsapp:
            st.link_button(
                f"{ICONS['whatsapp']} WhatsApp",
                f"https://wa.me/{whatsapp.replace('+', '').replace(' ', '')}?text=Hi, I need help with order {order['order_id']}",
                use_container_width=True
            )

    with col3:
        if st.button("🔄 Track Another Order", use_container_width=True):
            st.session_state['track_order_id'] = None
            st.rerun()


def render_order_summary(order):
    """Render compact order summary"""
    items = order.get('items', [])

    st.write("**Items:**")
    for item in items:
        st.write(f"• {item.get('name', 'Item')} × {item.get('quantity', 1)}")

    st.write(f"**Total:** {format_price(order.get('grand_total', 0))}")
    st.write(f"**Payment:** {order.get('payment_method', 'COD')} ({order.get('payment_status', 'Pending')})")


if __name__ == "__main__":
    render()
