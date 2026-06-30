"""
Cart Page for Home Food Ordering Application
Displays cart items, quantity controls, pricing summary, and coupon functionality.
"""

import streamlit as st
from database import Database
from utils import (
    ICONS, format_price, truncate_text, get_cart_count,
    calculate_cart_total, clear_cart, update_cart_quantity,
    remove_from_cart
)
from payment import coupon_ui, CouponManager


def render():
    """Render the cart page"""
    db = Database()
    settings = db.get_all_settings()

    # Page title
    st.title(f"{ICONS['cart']} Your Cart")

    # Check if cart is empty
    cart_items = st.session_state.get('cart', [])

    if not cart_items:
        render_empty_cart()
        return

    # Main cart content
    col1, col2 = st.columns([3, 2])

    with col1:
        render_cart_items()

    with col2:
        render_order_summary(db, settings)


def render_empty_cart():
    """Render empty cart message"""
    st.markdown("""
    <div style="text-align: center; padding: 4rem 2rem; background: #f8f9fa;
                border-radius: 20px; margin: 2rem 0;">
        <div style="font-size: 6rem; margin-bottom: 1rem;">🛒</div>
        <h2 style="color: #2d3436; margin-bottom: 0.5rem;">Your cart is empty</h2>
        <p style="color: #636e72; margin-bottom: 2rem;">
            Looks like you haven't added anything to your cart yet
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Browse Menu", use_container_width=True, type="primary"):
            st.session_state['current_page'] = 'menu'
            st.rerun()


def render_cart_items():
    """Render all cart items with quantity controls"""
    cart = st.session_state.get('cart', [])

    st.subheader(f"Cart Items ({len(cart)})")

    for item in cart:
        render_cart_item(item)

    # Clear cart button
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("Clear Cart", use_container_width=True):
            clear_cart()
            st.toast("Cart cleared!")
            st.rerun()


def render_cart_item(item):
    """Render single cart item"""
    image_url = item.get('image_path') or "https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=200"

    # Create container for item
    with st.container():
        st.markdown(f'''
        <div style="display: flex; align-items: start; gap: 1rem;
                    padding: 1.25rem; background: white; border-radius: 16px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.06); margin-bottom: 1rem;
                    border: 1px solid #f0f0f0;">
            <img src="{image_url}" style="width: 100px; height: 100px; object-fit: cover;
                 border-radius: 12px;">
            <div style="flex: 1;">
                <h4 style="margin: 0 0 0.5rem 0; color: #2d3436;">{item.get('name', 'Item')}</h4>
                <p style="margin: 0 0 0.5rem 0; color: #636e72; font-size: 0.9rem;">
                    {'🥗 Veg' if item.get('food_type') == 'Veg' else '🍗 Non-Veg'}
                </p>
                <p style="margin: 0; color: #ff6b35; font-weight: 600; font-size: 1.1rem;">
                    {format_price(item.get('price', 0))}
                </p>
            </div>
            <div style="text-align: right;">
                <p style="color: #2d3436; font-weight: 700; font-size: 1.2rem; margin: 0;">
                    {format_price(item.get('price', 0) * item.get('quantity', 1))}
                </p>
            </div>
        </div>
        ''', unsafe_allow_html=True)

        # Quantity controls
        col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

        with col1:
            if st.button("➖", key=f"dec_{item['id']}", use_container_width=True):
                new_qty = item.get('quantity', 1) - 1
                if new_qty <= 0:
                    remove_from_cart(item['id'])
                else:
                    update_cart_quantity(item['id'], new_qty)
                st.rerun()

        with col2:
            st.markdown(f"""
            <div style="text-align: center; padding: 0.5rem; font-weight: 600; font-size: 1.1rem;">
                {item.get('quantity', 1)}
            </div>
            """, unsafe_allow_html=True)

        with col3:
            if st.button("➕", key=f"inc_{item['id']}", use_container_width=True):
                new_qty = item.get('quantity', 1) + 1
                update_cart_quantity(item['id'], new_qty)
                st.rerun()

        with col4:
            pass

        with col5:
            if st.button("🗑️ Remove", key=f"remove_{item['id']}", use_container_width=True):
                remove_from_cart(item['id'])
                st.toast(f"Removed {item['name']} from cart")
                st.rerun()


def render_order_summary(db, settings):
    """Render order summary section"""
    st.subheader("Order Summary")

    cart = st.session_state.get('cart', [])

    # Calculate totals
    subtotal = sum(item['price'] * item.get('quantity', 1) for item in cart)

    # Get settings
    delivery_charges = float(settings.get('delivery_charges', 30))
    free_delivery_above = float(settings.get('free_delivery_above', 500))
    gst_percentage = float(settings.get('gst_percentage', 5))

    # Calculate delivery based on subtotal
    final_delivery = 0 if subtotal >= free_delivery_above else delivery_charges

    # GST
    gst_amount = round(subtotal * (gst_percentage / 100), 2)

    # Coupon discount
    coupon_discount = st.session_state.get('coupon_discount', 0)

    # Grand total
    grand_total = subtotal + gst_amount + final_delivery - coupon_discount

    # Display summary
    st.markdown(f"""
    <div style="background: white; border-radius: 16px; padding: 1.5rem;
                box-shadow: 0 2px 10px rgba(0,0,0,0.06); border: 1px solid #f0f0f0;">
        <!-- Items List -->
        <div style="max-height: 200px; overflow-y: auto; margin-bottom: 1rem;">
            {render_items_summary(cart)}
        </div>

        <div style="border-top: 1px dashed #dfe6e9; padding-top: 1rem; margin-top: 1rem;">
            <!-- Subtotal -->
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
                <span style="color: #636e72;">Subtotal ({get_cart_count()} items)</span>
                <span style="font-weight: 500;">{format_price(subtotal)}</span>
            </div>

            <!-- GST -->
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
                <span style="color: #636e72;">GST ({gst_percentage}%)</span>
                <span style="font-weight: 500;">{format_price(gst_amount)}</span>
            </div>

            <!-- Delivery Charges -->
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
                <span style="color: #636e72;">Delivery Charges</span>
                {f'<span style="font-weight: 500; text-decoration: line-through; color: #999;">{format_price(delivery_charges)}</span><span style="color: #00b894; margin-left: 8px;">FREE</span>' if subtotal >= free_delivery_above else f'<span style="font-weight: 500;">{format_price(delivery_charges)}</span>'}
            </div>

            <!-- Discount -->
            {f'<div style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;"><span style="color: #00b894;">Coupon Discount</span><span style="color: #00b894; font-weight: 500;">-{format_price(coupon_discount)}</span></div>' if coupon_discount > 0 else ''}

            <!-- Divider -->
            <div style="border-top: 2px solid #2d3436; margin: 1rem 0;"></div>

            <!-- Grand Total -->
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-size: 1.1rem; font-weight: 600; color: #2d3436;">Grand Total</span>
                <span style="font-size: 1.5rem; font-weight: 700; color: #ff6b35;">{format_price(grand_total)}</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Savings message
    savings = 0
    if subtotal >= free_delivery_above:
        savings += delivery_charges
    if coupon_discount > 0:
        savings += coupon_discount

    if savings > 0:
        st.success(f"🎉 You're saving {format_price(savings)} on this order!")

    # Coupon section
    render_coupon_section(subtotal)

    # Checkout button
    st.markdown("---")

    if st.button(f"{ICONS['food']} Proceed to Checkout", use_container_width=True, type="primary"):
        st.session_state['current_page'] = 'checkout'
        st.session_state['checkout_total'] = grand_total
        st.session_state['checkout_subtotal'] = subtotal
        st.session_state['checkout_delivery'] = final_delivery
        st.session_state['checkout_gst'] = gst_amount
        st.session_state['checkout_discount'] = coupon_discount
        st.rerun()

    # Continue shopping
    if st.button("Continue Shopping", use_container_width=True):
        st.session_state['current_page'] = 'menu'
        st.rerun()


def render_items_summary(cart):
    """Render compact item summary"""
    items_html = ""

    for item in cart:
        items_html += f"""
        <div style="display: flex; justify-content: space-between; padding: 0.5rem 0;
                    border-bottom: 1px solid #f0f0f0;">
            <span style="color: #2d3436;">{truncate_text(item['name'], 20)} x {item.get('quantity', 1)}</span>
            <span style="color: #636e72;">{format_price(item['price'] * item.get('quantity', 1))}</span>
        </div>
        """

    return items_html


def render_coupon_section(subtotal):
    """Render coupon input section"""
    st.markdown("---")
    st.subheader(f"{ICONS['offer']} Apply Coupon")

    col1, col2 = st.columns([3, 1])

    with col1:
        coupon_code = st.text_input(
            "Enter coupon code",
            placeholder="Enter code",
            key="coupon_input_main",
            label_visibility="collapsed"
        )

    with col2:
        apply_btn = st.button("Apply", use_container_width=True)

    # Clear coupon button
    if st.session_state.get('applied_coupon'):
        if st.button("Remove Coupon", use_container_width=True):
            st.session_state['applied_coupon'] = None
            st.session_state['coupon_discount'] = 0
            st.toast("Coupon removed")
            st.rerun()

    # Apply coupon logic
    if apply_btn and coupon_code:
        coupon_manager = CouponManager()
        valid, coupon, message = coupon_manager.validate_coupon(coupon_code, subtotal)

        if valid:
            discount = coupon_manager.calculate_discount(coupon, subtotal)
            st.session_state['applied_coupon'] = coupon
            st.session_state['coupon_discount'] = discount
            st.success(f"✓ Coupon applied! You save {format_price(discount)}")
        else:
            st.error(message)

    # Show applied coupon
    if st.session_state.get('applied_coupon'):
        coupon = st.session_state['applied_coupon']
        st.info(f"🎫 Coupon: **{coupon['code']}** - {format_price(st.session_state.get('coupon_discount', 0))} discount")


def update_quantity(item_id, change):
    """Update item quantity"""
    cart = st.session_state.get('cart', [])

    for item in cart:
        if item['id'] == item_id:
            new_qty = item.get('quantity', 1) + change
            if new_qty <= 0:
                cart.remove(item)
            else:
                item['quantity'] = new_qty
            break

    st.session_state['cart'] = cart


def remove_item(item_id):
    """Remove item from cart"""
    cart = st.session_state.get('cart', [])
    cart = [item for item in cart if item['id'] != item_id]
    st.session_state['cart'] = cart


if __name__ == "__main__":
    render()
