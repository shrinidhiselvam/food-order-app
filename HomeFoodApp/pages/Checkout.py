"""
Checkout Page for Home Food Ordering Application
Handles customer details, delivery address, payment method selection, and order placement.
"""

import streamlit as st
from database import Database
from utils import (
    ICONS, format_price, validate_phone, validate_pincode,
    generate_id, get_cart_count, get_estimated_delivery_time,
    clear_cart
)
from auth import auth_manager
from payment import payment_ui, PaymentManager
import json
from datetime import datetime


def render():
    """Render the checkout page"""
    db = Database()
    settings = db.get_all_settings()

    # Check cart
    cart_items = st.session_state.get('cart', [])

    if not cart_items:
        st.warning("Your cart is empty!")
        if st.button("Browse Menu"):
            st.session_state['current_page'] = 'menu'
            st.rerun()
        return

    # Page title
    st.title(f"{ICONS['food']} Checkout")

    # Multi-step checkout
    render_checkout_steps(cart_items, db, settings)


def render_checkout_steps(cart_items, db, settings):
    """Render multi-step checkout process"""
    # Initialize step
    if 'checkout_step' not in st.session_state:
        st.session_state['checkout_step'] = 1

    # Progress indicator
    render_step_indicator()

    # Render current step
    current_step = st.session_state.get('checkout_step', 1)

    if current_step == 1:
        render_customer_details_step(db)

    elif current_step == 2:
        render_delivery_details_step(db, settings)

    elif current_step == 3:
        render_payment_step(db, settings, cart_items)

    elif current_step == 4:
        render_order_confirmation(db, settings, cart_items)


def render_step_indicator():
    """Render step progress indicator"""
    current_step = st.session_state.get('checkout_step', 1)

    steps = [
        {"num": 1, "name": "Details", "icon": "👤"},
        {"num": 2, "name": "Delivery", "icon": "📍"},
        {"num": 3, "name": "Payment", "icon": "💳"},
        {"num": 4, "name": "Confirm", "icon": "✅"}
    ]

    st.markdown("""
    <div style="display: flex; justify-content: space-between; margin: 2rem 0; padding: 1.5rem;
                background: white; border-radius: 16px; box-shadow: 0 2px 10px rgba(0,0,0,0.06);">
    """, unsafe_allow_html=True)

    cols = st.columns(4)

    for idx, step in enumerate(steps):
        with cols[idx]:
            is_current = step['num'] == current_step
            is_passed = step['num'] < current_step

            if is_passed:
                bg_color = "#00b894"
                text_color = "white"
            elif is_current:
                bg_color = "#ff6b35"
                text_color = "white"
            else:
                bg_color = "#f0f0f0"
                text_color = "#999"

            st.markdown(f"""
            <div style="text-align: center;">
                <div style="width: 50px; height: 50px; border-radius: 50%;
                            background: {bg_color}; color: {text_color};
                            display: inline-flex; align-items: center;
                            justify-content: center; font-size: 1.5rem;
                            margin-bottom: 0.5rem;">
                    {'✓' if is_passed else step['icon']}
                </div>
                <p style="margin: 0; font-weight: {'600' if is_current else '400'};
                          color: {'#2d3436' if is_current or is_passed else '#999'};">
                    {step['name']}
                </p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def render_customer_details_step(db):
    """Render customer details form"""
    st.subheader(f"{ICONS['contact']} Your Details")

    # Check if customer is logged in
    customer = auth_manager.get_customer_info()

    with st.form("customer_details"):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Full Name *",
                value=customer.get('name', '') if customer else '',
                placeholder="Enter your name"
            )

        with col2:
            phone = st.text_input(
                "Phone Number *",
                value=customer.get('phone', '') if customer else '',
                placeholder="10-digit mobile number",
                max_chars=10
            )

        email = st.text_input(
            "Email (Optional)",
            value=customer.get('email', '') if customer else '',
            placeholder="your@email.com"
        )

        # Navigation buttons
        col1, col2, col3 = st.columns([1, 2, 1])

        with col1:
            st.button("← Back", disabled=True, use_container_width=True)

        with col3:
            submitted = st.form_submit_button("Continue →", use_container_width=True, type="primary")

        if submitted:
            # Validation
            if not name:
                st.error("Please enter your name")
            elif not validate_phone(phone):
                st.error("Please enter a valid 10-digit phone number")
            else:
                # Save to session
                st.session_state['checkout_name'] = name
                st.session_state['checkout_phone'] = phone
                st.session_state['checkout_email'] = email

                # Register/login customer
                customer_data = {'name': name, 'phone': phone, 'email': email}
                success, msg = auth_manager.register_or_login_customer(customer_data)

                # Move to next step
                st.session_state['checkout_step'] = 2
                st.rerun()


def render_delivery_details_step(db, settings):
    """Render delivery details form"""
    st.subheader(f"{ICONS['location']} Delivery Address")

    # Get available delivery areas
    delivery_areas = settings.get('delivery_areas', 'All Areas').split(',')

    customer = auth_manager.get_customer_info()

    with st.form("delivery_details"):
        address = st.text_area(
            "Delivery Address *",
            value=customer.get('address', '') if customer else '',
            placeholder="House/Flat No., Building Name, Street Name",
            height=100
        )

        col1, col2 = st.columns(2)

        with col1:
            landmark = st.text_input(
                "Landmark (Optional)",
                value=customer.get('landmark', '') if customer else '',
                placeholder="Near..."
            )

        with col2:
            pincode = st.text_input(
                "Pincode *",
                value=customer.get('pincode', '') if customer else '',
                placeholder="6-digit pincode",
                max_chars=6
            )

        # Delivery area selection
        selected_area = st.selectbox(
            "Delivery Area",
            options=delivery_areas,
            index=0
        )

        delivery_instructions = st.text_area(
            "Delivery Instructions (Optional)",
            placeholder="Any specific instructions for delivery...",
            height=80
        )

        # Show estimated delivery time
        est_time = settings.get('estimated_delivery_time', 45)
        st.info(f"⏱️ Estimated delivery time: {est_time} minutes")

        # Navigation buttons
        col1, col2, col3 = st.columns([1, 2, 1])

        with col1:
            back = st.form_submit_button("← Back", use_container_width=True)

        with col3:
            submitted = st.form_submit_button("Continue →", use_container_width=True, type="primary")

        if back:
            st.session_state['checkout_step'] = 1
            st.rerun()

        if submitted:
            # Validation
            if not address:
                st.error("Please enter delivery address")
            elif not pincode or not validate_pincode(pincode):
                st.error("Please enter a valid 6-digit pincode")
            else:
                # Save to session
                st.session_state['checkout_address'] = address
                st.session_state['checkout_landmark'] = landmark
                st.session_state['checkout_pincode'] = pincode
                st.session_state['checkout_area'] = selected_area
                st.session_state['checkout_instructions'] = delivery_instructions

                # Move to next step
                st.session_state['checkout_step'] = 3
                st.rerun()


def render_payment_step(db, settings, cart_items):
    """Render payment method selection"""
    st.subheader(f"{ICONS['cod']} Select Payment Method")

    # Order summary
    render_payment_summary(db, settings, cart_items)

    # Get settings
    upi_id = settings.get('upi_id', 'homekitchen@upi')

    # Payment options
    payment_options = {
        'COD': {'name': 'Cash on Delivery', 'icon': '💵', 'desc': 'Pay when order arrives'},
        'UPI': {'name': 'UPI Payment', 'icon': '📱', 'desc': 'Pay via UPI app'},
        'UPI QR': {'name': 'Scan QR Code', 'icon': '📲', 'desc': 'Scan & pay instantly'}
    }

    # Display payment options
    cols = st.columns(3)

    for idx, (key, option) in enumerate(payment_options.items()):
        with cols[idx]:
            is_selected = st.session_state.get('selected_payment') == key

            st.markdown(f"""
            <div style="background: {'#fff3cd' if is_selected else 'white'}; padding: 1.5rem;
                        border-radius: 16px; text-align: center;
                        border: 2px solid {'#ff6b35' if is_selected else '#f0f0f0'};
                        cursor: pointer; transition: all 0.3s ease;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">{option['icon']}</div>
                <h4 style="margin: 0 0 0.25rem 0; color: #2d3436;">{option['name']}</h4>
                <p style="margin: 0; font-size: 0.85rem; color: #636e72;">{option['desc']}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Select", key=f"pay_{key}", use_container_width=True):
                st.session_state['selected_payment'] = key

    st.markdown("---")

    # Show QR code if QR payment selected
    if st.session_state.get('selected_payment') == 'UPI QR':
        render_qr_payment(upi_id, st.session_state.get('checkout_total', 0))

    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button("← Back", use_container_width=True):
            st.session_state['checkout_step'] = 2
            st.rerun()

    with col3:
        if st.button("Place Order", use_container_width=True, type="primary"):
            if not st.session_state.get('selected_payment'):
                st.warning("Please select a payment method")
            else:
                # Process order
                process_order(db, settings, cart_items)


def render_qr_payment(upi_id, amount):
    """Render QR code payment section"""
    from payment import PaymentManager

    payment_manager = PaymentManager()
    qr_base64 = payment_manager.generate_qr_code(upi_id, amount)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: white;
                    border-radius: 16px; box-shadow: 0 2px 10px rgba(0,0,0,0.06);">
            <img src="data:image/png;base64,{qr_base64}" style="width: 200px; border-radius: 12px;">
            <p style="margin: 1rem 0 0 0; font-size: 0.9rem; color: #636e72;">
                Scan with any UPI app
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style="padding: 1rem;">
            <h4 style="margin-bottom: 1rem; color: #2d3436;">Payment Details</h4>
            <p style="margin: 0.5rem 0;"><strong>UPI ID:</strong> {upi_id}</p>
            <p style="margin: 0.5rem 0;"><strong>Amount:</strong> {format_price(amount)}</p>
            <hr style="margin: 1rem 0;">
            <p style="font-size: 0.9rem; color: #636e72;">
                <strong>Steps:</strong><br>
                1. Open your UPI app (Google Pay, PhonePe, etc.)<br>
                2. Scan the QR code<br>
                3. Enter exact amount: <strong>{format_price(amount)}</strong><br>
                4. Complete payment<br>
                5. Click "I have completed payment" below
            </p>
        </div>
        """, unsafe_allow_html=True)

        transaction_id = st.text_input("Enter UTR/Transaction ID (optional)", placeholder="e.g., 123456789")
        if transaction_id:
            st.session_state['transaction_id'] = transaction_id

        if st.button("✓ I have completed payment", use_container_width=True, type="primary"):
            st.session_state['payment_completed'] = True
            st.success("Payment received! Click 'Place Order' to continue.")


def render_payment_summary(db, settings, cart_items):
    """Render order summary for payment step"""
    cart = st.session_state.get('cart', [])
    subtotal = sum(item['price'] * item.get('quantity', 1) for item in cart)

    delivery_charges = float(settings.get('delivery_charges', 30))
    free_delivery_above = float(settings.get('free_delivery_above', 500))
    gst_percentage = float(settings.get('gst_percentage', 5))

    gst_amount = round(subtotal * (gst_percentage / 100), 2)
    discount = st.session_state.get('coupon_discount', 0)
    final_delivery = 0 if subtotal >= free_delivery_above else delivery_charges
    grand_total = subtotal + gst_amount + final_delivery - discount

    st.session_state['checkout_total'] = grand_total

    with st.expander("Order Summary", expanded=False):
        st.markdown(f"""
        | | |
        |---|---|
        | **Items ({get_cart_count()})** | {format_price(subtotal)} |
        | **GST** | {format_price(gst_amount)} |
        | **Delivery** | {format_price(final_delivery) if final_delivery > 0 else 'FREE'} |
        {'| **Discount** | -' + format_price(discount) + ' |' if discount > 0 else ''}
        | **Total** | **{format_price(grand_total)}** |
        """)


def process_order(db, settings, cart_items):
    """Process and place the order"""
    try:
        # Generate order ID
        order_id = generate_id('ORD')

        # Prepare order data
        cart = st.session_state.get('cart', [])
        subtotal = sum(item['price'] * item.get('quantity', 1) for item in cart)

        delivery_charges = float(settings.get('delivery_charges', 30))
        free_delivery_above = float(settings.get('free_delivery_above', 500))
        gst_percentage = float(settings.get('gst_percentage', 5))

        gst_amount = round(subtotal * (gst_percentage / 100), 2)
        discount = st.session_state.get('coupon_discount', 0)
        final_delivery = 0 if subtotal >= free_delivery_above else delivery_charges
        grand_total = subtotal + gst_amount + final_delivery - discount

        est_time = settings.get('estimated_delivery_time', 45)

        order_data = {
            'customer_id': st.session_state.get('customer_id'),
            'customer_name': st.session_state.get('checkout_name', ''),
            'customer_phone': st.session_state.get('checkout_phone', ''),
            'delivery_address': st.session_state.get('checkout_address', ''),
            'landmark': st.session_state.get('checkout_landmark', ''),
            'pincode': st.session_state.get('checkout_pincode', ''),
            'delivery_instructions': st.session_state.get('checkout_instructions', ''),
            'items': cart,
            'subtotal': subtotal,
            'gst': gst_amount,
            'delivery_charges': final_delivery,
            'discount': discount,
            'grand_total': grand_total,
            'payment_method': st.session_state.get('selected_payment', 'COD'),
            'payment_status': 'Pending' if st.session_state.get('selected_payment') != 'COD' else 'COD',
            'coupon_code': st.session_state.get('applied_coupon', {}).get('code', ''),
            'estimated_delivery_time': f"{est_time} mins"
        }

        # Create order
        order_id, order_db_id = db.create_order(order_data)

        # Create payment record
        if st.session_state.get('selected_payment') != 'COD':
            from payment import PaymentManager
            pm = PaymentManager()
            payment_data = {
                'order_id': order_id,
                'payment_method': st.session_state.get('selected_payment'),
                'amount': grand_total,
                'transaction_id': st.session_state.get('transaction_id', ''),
                'payment_status': 'Completed' if st.session_state.get('payment_completed') else 'Pending',
                'upi_id': settings.get('upi_id', '')
            }
            pm.create_payment_record(order_id, payment_data.get('payment_method'), grand_total, payment_data.get('upi_id'))

            if st.session_state.get('payment_completed'):
                db.update_payment_status(order_id, 'Completed')

        # Update coupon usage if applicable
        if st.session_state.get('applied_coupon'):
            from payment import CouponManager
            coupon_manager = CouponManager()
            coupon_manager.use_coupon(st.session_state['applied_coupon']['code'])

        # Save order ID
        st.session_state['last_order_id'] = order_id
        st.session_state['last_order_total'] = grand_total

        # Clear cart
        clear_cart()

        # Move to confirmation
        st.session_state['checkout_step'] = 4
        st.rerun()

    except Exception as e:
        st.error(f"Error placing order: {str(e)}")


def render_order_confirmation(db, settings, cart_items):
    """Render order confirmation page"""
    order_id = st.session_state.get('last_order_id')
    order_total = st.session_state.get('last_order_total', 0)

    # Success animation
    st.markdown(f'''
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #00b894, #00a085);
                border-radius: 20px; color: white; margin: 2rem 0;">
        <div style="font-size: 5rem; margin-bottom: 1rem; animation: bounce 1s;">
            ✅
        </div>
        <h2 style="margin-bottom: 0.5rem;">Order Placed Successfully!</h2>
        <p style="opacity: 0.9;">Your delicious food will arrive soon</p>
    </div>
    ''', unsafe_allow_html=True)

    # Order details
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 16px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.06); text-align: center;">
            <p style="color: #636e72; margin: 0; font-size: 0.9rem;">Order ID</p>
            <h3 style="color: #ff6b35; margin: 0.5rem 0 0 0;">{order_id}</h3>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 16px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.06); text-align: center;">
            <p style="color: #636e72; margin: 0; font-size: 0.9rem;">Amount Paid</p>
            <h3 style="color: #2d3436; margin: 0.5rem 0 0 0;">{format_price(order_total)}</h3>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        est_time = settings.get('estimated_delivery_time', 45)
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 16px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.06); text-align: center;">
            <p style="color: #636e72; margin: 0; font-size: 0.9rem;">Estimated Delivery</p>
            <h3 style="color: #2d3436; margin: 0.5rem 0 0 0;">{est_time} mins</h3>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Order tracking info
    st.markdown(f"""
    <div style="background: #f8f9fa; padding: 1.5rem; border-radius: 16px; margin: 2rem 0;">
        <h4 style="margin-top: 0; color: #2d3436;">What happens next?</h4>
        <ol style="color: #636e72; line-height: 2;">
            <li>Your order is received by the kitchen</li>
            <li>Food is being prepared with love</li>
            <li>A delivery partner picks up your order</li>
            <li>Your food arrives at your doorstep</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)

    # Action buttons
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button("Track Order", use_container_width=True, type="primary"):
            st.session_state['current_page'] = 'track_order'
            st.session_state['track_order_id'] = order_id
            st.rerun()

    with col3:
        if st.button("Order Again", use_container_width=True):
            st.session_state['current_page'] = 'menu'
            st.rerun()

    # Additional info
    phone = settings.get('phone_number', '+91 9876543210')
    whatsapp = settings.get('whatsapp_number', '')

    st.markdown("---")
    st.markdown(f"""
    <div style="text-align: center; padding: 1rem; background: #fff3cd;
                border-radius: 12px; border: 1px solid #ffc107;">
        <p style="margin: 0; color: #856404;">
            Need help? Call us at <strong>{phone}</strong>
            or <a href="https://wa.me/{whatsapp.replace('+', '').replace(' ', '')}" target="_blank">WhatsApp us</a>
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    render()
