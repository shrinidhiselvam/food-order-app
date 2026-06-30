"""
Payment Module for Home Food Ordering Application
Handles various payment methods including COD, UPI, and QR Code payments.
"""

import streamlit as st
import qrcode
import os
from io import BytesIO
import base64
from typing import Optional, Dict, Tuple
from datetime import datetime
from database import Database
import uuid


class PaymentManager:
    """Manager for payment operations"""

    def __init__(self, db: Database = None):
        """Initialize payment manager"""
        self.db = db or Database()

    @staticmethod
    def generate_qr_code(upi_id: str, amount: float, name: str = "Home Kitchen",
                        transaction_note: str = "Food Order Payment") -> str:
        """
        Generate UPI QR code and return as base64 string
        """
        # UPI deeplink format
        upi_link = f"upi://pay?pa={upi_id}&pn={name}&am={amount:.2f}&cu=INR&tn={transaction_note}"

        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(upi_link)
        qr.make(fit=True)

        # Create image
        img = qr.make_image(fill_color="#ff6b35", back_color="white")

        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode()

        return img_base64

    @staticmethod
    def generate_qr_code_image(upi_id: str, amount: float, name: str = "Home Kitchen",
                               save_path: str = None) -> Optional[str]:
        """
        Generate QR code and save as image file
        Returns: path to saved image or None
        """
        try:
            upi_link = f"upi://pay?pa={upi_id}&pn={name}&am={amount:.2f}&cu=INR&tn=Food Order Payment"

            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=10,
                border=4,
            )
            qr.add_data(upi_link)
            qr.make(fit=True)

            img = qr.make_image(fill_color="#ff6b35", back_color="white")

            if save_path:
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                img.save(save_path, format="PNG")
                return save_path
            else:
                return None
        except Exception as e:
            print(f"Error generating QR code: {e}")
            return None

    def create_payment_record(self, order_id: str, payment_method: str, amount: float,
                              upi_id: str = None) -> Tuple[bool, str]:
        """
        Create a payment record in database
        Returns: (success: bool, message: str)
        """
        try:
            payment_data = {
                'order_id': order_id,
                'payment_method': payment_method,
                'amount': amount,
                'payment_status': 'Pending',
                'upi_id': upi_id,
                'transaction_id': f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
            }

            # For UPI payment, generate QR code
            if payment_method == 'UPI QR':
                qr_path = f"assets/qr_{order_id}.png"
                self.generate_qr_code_image(upi_id, amount, save_path=qr_path)
                payment_data['qr_code_path'] = qr_path

            payment_id = self.db.create_payment(payment_data)
            return True, payment_data.get('transaction_id')
        except Exception as e:
            return False, str(e)

    def update_payment_status(self, order_id: str, status: str,
                             transaction_id: str = None) -> bool:
        """Update payment status"""
        try:
            payment_data = {
                'payment_status': status,
                'transaction_id': transaction_id
            }
            self.db.update_payment(order_id, payment_data)

            # Also update order payment status
            self.db.update_payment_status(order_id, status)
            return True
        except Exception:
            return False

    def get_payment_status(self, order_id: str) -> Optional[Dict]:
        """Get payment status for order"""
        return self.db.get_payment_by_order(order_id)


class PaymentMethod:
    """Base class for payment methods"""
    METHODS = {
        'COD': 'Cash on Delivery',
        'UPI': 'UPI Payment',
        'UPI QR': 'Scan QR Code'
    }

    def __init__(self, method_name: str):
        self.method_name = method_name

    def process(self, amount: float, **kwargs) -> Dict:
        """Process payment - to be overridden"""
        return {
            'success': False,
            'message': 'Method not implemented'
        }


class CashOnDelivery(PaymentMethod):
    """Cash on Delivery payment"""

    def __init__(self):
        super().__init__('COD')

    def process(self, amount: float, **kwargs) -> Dict:
        """Process COD payment"""
        return {
            'success': True,
            'message': 'Cash on Delivery selected',
            'status': 'Pending',
            'payment_id': f"COD{datetime.now().strftime('%Y%m%d%H%M%S')}"
        }


class UPIPayment(PaymentMethod):
    """UPI Payment"""

    def __init__(self, upi_id: str):
        super().__init__('UPI')
        self.upi_id = upi_id

    def generate_upi_link(self, amount: float, name: str = "Home Kitchen",
                          transaction_note: str = "Food Order") -> str:
        """Generate UPI payment link"""
        return f"upi://pay?pa={self.upi_id}&pn={name}&am={amount:.2f}&cu=INR&tn={transaction_note}"

    def process(self, amount: float, **kwargs) -> Dict:
        """Process UPI payment"""
        upi_link = self.generate_upi_link(amount)
        qr_base64 = PaymentManager.generate_qr_code(self.upi_id, amount)

        return {
            'success': True,
            'message': 'UPI payment initiated',
            'status': 'Pending',
            'upi_link': upi_link,
            'qr_code': qr_base64,
            'payment_id': f"UPI{datetime.now().strftime('%Y%m%d%H%M%S')}"
        }


class QRCodePayment(PaymentMethod):
    """QR Code Payment"""

    def __init__(self, upi_id: str):
        super().__init__('UPI QR')
        self.upi_id = upi_id

    def process(self, amount: float, **kwargs) -> Dict:
        """Generate QR code for payment"""
        transaction_id = f"QR{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"

        # Generate QR code
        qr_base64 = PaymentManager.generate_qr_code(
            self.upi_id,
            amount,
            transaction_note=f"Order Payment - {transaction_id}"
        )

        return {
            'success': True,
            'message': 'QR Code generated',
            'status': 'Pending',
            'qr_code': qr_base64,
            'transaction_id': transaction_id,
            'payment_id': transaction_id,
            'upi_id': self.upi_id
        }


class PaymentUI:
    """UI components for payment"""

    def __init__(self, db: Database = None):
        self.db = db or Database()
        self.manager = PaymentManager(self.db)

    def render_payment_options(self, total_amount: float) -> Tuple[str, bool]:
        """
        Render payment method selection
        Returns: (selected_method: str, confirmed: bool)
        """
        st.subheader("Select Payment Method")

        # Get UPI ID from settings
        upi_id = self.db.get_setting('upi_id') or 'homekitchen@upi'

        # Payment options
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("💵 Cash on Delivery", use_container_width=True, type="primary"):
                st.session_state['selected_payment_method'] = 'COD'
                st.session_state['show_payment_details'] = 'COD'

        with col2:
            if st.button("📱 UPI Payment", use_container_width=True):
                st.session_state['selected_payment_method'] = 'UPI'
                st.session_state['show_payment_details'] = 'UPI'

        with col3:
            if st.button("📲 Scan QR Code", use_container_width=True):
                st.session_state['selected_payment_method'] = 'UPI QR'
                st.session_state['show_payment_details'] = 'UPI QR'

        # Show selected payment details
        selected_method = st.session_state.get('selected_payment_method', 'COD')
        confirmed = False

        if st.session_state.get('show_payment_details') == 'COD':
            confirmed = self._render_cod_flow()

        elif st.session_state.get('show_payment_details') == 'UPI':
            confirmed = self._render_upi_flow(upi_id, total_amount)

        elif st.session_state.get('show_payment_details') == 'UPI QR':
            confirmed = self._render_qr_flow(upi_id, total_amount)

        return selected_method, confirmed

    def _render_cod_flow(self) -> bool:
        """Render Cash on Delivery flow"""
        st.divider()
        st.markdown("### Cash on Delivery")
        st.info("💵 Pay with cash when your order is delivered")

        st.markdown("""
        **How it works:**
        1. Place your order
        2. Keep exact change ready
        3. Pay when the delivery arrives
        """)

        if st.button("Confirm Cash on Delivery", use_container_width=True, type="primary"):
            st.session_state['payment_confirmed'] = True
            st.success("COD selected! You can pay when your order arrives.")
            return True

        return False

    def _render_upi_flow(self, upi_id: str, amount: float) -> bool:
        """Render UPI payment flow"""
        st.divider()
        st.markdown("### UPI Payment")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown(f"""
            **UPI ID:** `{upi_id}`

            **Amount:** ₹{amount:.2f}

            Copy the UPI ID and make payment from your UPI app:
            - PhonePe
            - Google Pay
            - Paytm
            - BHIM
            - Amazon Pay
            """)

            # Generate UPI link
            upi_payment = UPIPayment(upi_id)
            result = upi_payment.process(amount)

            if st.button("📋 Copy UPI ID", use_container_width=True):
                st.toast("UPI ID copied to clipboard!")

        with col2:
            st.markdown("**Scan to Pay**")
            qr_base64 = result.get('qr_code', '')
            if qr_base64:
                st.markdown(f'''
                <div style="text-align: center; padding: 1rem; background: white;
                            border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                    <img src="data:image/png;base64,{qr_base64}" width="150">
                </div>
                ''', unsafe_allow_html=True)

        st.divider()

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("I have completed the payment ✓", use_container_width=True, type="primary"):
                st.session_state['payment_confirmed'] = True
                return True

        return False

    def _render_qr_flow(self, upi_id: str, amount: float) -> bool:
        """Render QR code payment flow"""
        st.divider()
        st.markdown("### Scan QR Code to Pay")

        qr_payment = QRCodePayment(upi_id)
        result = qr_payment.process(amount)

        col1, col2 = st.columns([1, 2])

        with col1:
            qr_base64 = result.get('qr_code', '')
            if qr_base64:
                st.markdown(f'''
                <div style="text-align: center; padding: 1.5rem; background: white;
                            border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                    <img src="data:image/png;base64,{qr_base64}" width="200">
                    <p style="color: #666; margin-top: 1rem; font-size: 0.9rem;">
                        Scan with any UPI app
                    </p>
                </div>
                ''', unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            **Payment Details:**

            | | |
            |---|---|
            | **UPI ID** | `{upi_id}` |
            | **Amount** | ₹{amount:.2f} |
            | **Reference** | {result.get('transaction_id', 'N/A')} |

            **Steps to pay:**

            1. Open your UPI app (GPay, PhonePe, Paytm, etc.)
            2. Scan the QR code
            3. Enter the exact amount: **₹{amount:.2f}**
            4. Complete the payment
            5. Click "I have completed payment" below
            """)

            st.divider()

            transaction_id = st.text_input(
                "Enter UTR/Transaction ID (optional)",
                placeholder="e.g., 123456789012",
                key="qr_transaction_id"
            )

            col1, col2 = st.columns(2)
            with col1:
                if st.button("✓ I have completed payment", use_container_width=True, type="primary"):
                    st.session_state['payment_confirmed'] = True
                    st.session_state['transaction_id'] = transaction_id or result.get('transaction_id')
                    return True

            with col2:
                if st.button("← Choose Different Method", use_container_width=True):
                    st.session_state['show_payment_details'] = None
                    st.rerun()

        return False

    def render_payment_success(self, order_id: str, amount: float):
        """Render payment success page"""
        st.markdown('''
        <div style="text-align: center; padding: 3rem; background: linear-gradient(135deg, #00b894, #00a085);
                    border-radius: 20px; color: white; margin: 2rem 0;">
            <h1 style="font-size: 4rem; margin-bottom: 1rem;">✓</h1>
            <h2 style="margin-bottom: 0.5rem;">Payment Successful!</h2>
            <p style="opacity: 0.9;">Your order has been confirmed</p>
        </div>
        ''', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col2:
            st.info(f"Order ID: **{order_id}**")
            st.info(f"Amount Paid: **₹{amount:.2f}**")

    def render_payment_pending(self, order_id: str, amount: float):
        """Render payment pending page"""
        st.markdown('''
        <div style="text-align: center; padding: 3rem; background: linear-gradient(135deg, #fdcb6e, #e17055);
                    border-radius: 20px; color: white; margin: 2rem 0;">
            <h1 style="font-size: 4rem; margin-bottom: 1rem;">⏳</h1>
            <h2 style="margin-bottom: 0.5rem;">Payment Pending</h2>
            <p style="opacity: 0.9;">Please complete your payment</p>
        </div>
        ''', unsafe_allow_html=True)

        st.info(f"Order ID: **{order_id}**")
        st.info(f"Amount Due: **₹{amount:.2f}**")

    def render_payment_failed(self, order_id: str, amount: float):
        """Render payment failed page"""
        st.markdown('''
        <div style="text-align: center; padding: 3rem; background: linear-gradient(135deg, #d63031, #e74c3c);
                    border-radius: 20px; color: white; margin: 2rem 0;">
            <h1 style="font-size: 4rem; margin-bottom: 1rem;">✕</h1>
            <h2 style="margin-bottom: 0.5rem;">Payment Failed</h2>
            <p style="opacity: 0.9;">Please try again or choose a different payment method</p>
        </div>
        ''', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Try Again", use_container_width=True):
                st.session_state['payment_confirmed'] = False
                st.rerun()

        with col2:
            if st.button("Choose Different Method", use_container_width=True):
                st.session_state['show_payment_details'] = None
                st.rerun()


# Initialize payment UI
payment_ui = PaymentUI()


class CouponManager:
    """Manager for coupon operations"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def validate_coupon(self, code: str, subtotal: float) -> Tuple[bool, Dict, str]:
        """
        Validate a coupon code
        Returns: (valid: bool, coupon_data: Dict, message: str)
        """
        code = code.strip().upper()

        if not code:
            return False, {}, "Please enter a coupon code"

        coupon = self.db.get_coupon_by_code(code)

        if not coupon:
            return False, {}, "Invalid coupon code"

        # Check minimum order amount
        if subtotal < coupon.get('min_order_amount', 0):
            return False, {}, f"Minimum order amount is ₹{coupon['min_order_amount']}"

        # Check usage limit
        if coupon.get('usage_limit', 0) > 0 and coupon.get('used_count', 0) >= coupon['usage_limit']:
            return False, {}, "This coupon has reached its usage limit"

        return True, coupon, "Coupon applied successfully!"

    def calculate_discount(self, coupon: Dict, subtotal: float) -> float:
        """Calculate discount amount from coupon"""
        if not coupon:
            return 0

        if coupon['discount_type'] == 'percentage':
            discount = subtotal * (coupon['discount_value'] / 100)
            max_discount = coupon.get('max_discount', 0)
            if max_discount > 0:
                discount = min(discount, max_discount)
        else:
            discount = coupon['discount_value']

        return round(discount, 2)

    def use_coupon(self, code: str) -> bool:
        """Mark coupon as used"""
        return self.db.use_coupon(code.upper())


class CouponUI:
    """UI components for coupon"""

    def __init__(self, db: Database = None):
        self.db = db or Database()
        self.manager = CouponManager(self.db)

    def render_coupon_input(self, subtotal: float) -> Tuple[float, str]:
        """
        Render coupon input
        Returns: (discount_amount: float, coupon_code: str)
        """
        st.subheader("Apply Coupon")

        col1, col2, col3 = st.columns([3, 1, 1])

        with col1:
            coupon_code = st.text_input(
                "Enter coupon code",
                placeholder="e.g., SAVE20",
                key="coupon_input"
            )

        with col2:
            submitted = st.button("Apply", use_container_width=True)

        with col3:
            cleared = st.button("Clear", use_container_width=True)

        if cleared:
            st.session_state['applied_coupon'] = None
            st.session_state['coupon_discount'] = 0
            st.toast("Coupon removed")
            return 0, ''

        if submitted and coupon_code:
            valid, coupon, message = self.manager.validate_coupon(coupon_code, subtotal)

            if valid:
                discount = self.manager.calculate_discount(coupon, subtotal)
                st.session_state['applied_coupon'] = coupon
                st.session_state['coupon_discount'] = discount
                st.success(f"✓ {message} - You save ₹{discount}")
                return discount, coupon['code']
            else:
                st.error(message)
                return 0, ''

        # Return existing applied coupon
        if st.session_state.get('applied_coupon'):
            coupon = st.session_state['applied_coupon']
            discount = st.session_state.get('coupon_discount', 0)
            st.info(f"Coupon applied: **{coupon['code']}** - Save ₹{discount}")
            return discount, coupon['code']

        return 0, ''


# Initialize coupon UI
coupon_ui = CouponUI()
