"""
Authentication Module for Home Food Ordering Application
Handles both customer and admin authentication.
"""

import streamlit as st
from typing import Optional, Dict, Tuple
from database import Database
import bcrypt
from datetime import datetime


class AuthManager:
    """Manager for authentication operations"""

    def __init__(self, db: Database = None):
        """Initialize auth manager"""
        self.db = db or Database()

    # ==================== ADMIN AUTHENTICATION ====================

    def verify_admin_login(self, username: str, password: str) -> Tuple[bool, str]:
        """
        Verify admin credentials
        Returns: (success: bool, message: str)
        """
        if not username or not password:
            return False, "Please enter both username and password"

        # Clean inputs
        username = username.strip().lower()

        # Verify against database
        if self.db.verify_admin(username, password):
            # Update last login
            self.db.update_admin_last_login(username)
            return True, "Login successful"
        else:
            return False, "Invalid username or password"

    def admin_login(self, username: str, password: str) -> bool:
        """Process admin login"""
        success, message = self.verify_admin_login(username, password)
        if success:
            st.session_state['is_admin'] = True
            st.session_state['admin_username'] = username
            st.session_state['admin_login_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            return True
        else:
            st.error(message)
            return False

    def admin_logout(self):
        """Process admin logout"""
        st.session_state['is_admin'] = False
        st.session_state['admin_username'] = None
        st.session_state['admin_login_time'] = None
        return True

    def is_admin_logged_in(self) -> bool:
        """Check if admin is logged in"""
        return st.session_state.get('is_admin', False)

    def get_admin_username(self) -> Optional[str]:
        """Get logged in admin username"""
        return st.session_state.get('admin_username')

    def change_admin_password(self, current_password: str, new_password: str,
                              confirm_password: str) -> Tuple[bool, str]:
        """Change admin password"""
        username = self.get_admin_username()
        if not username:
            return False, "Admin not logged in"

        if not current_password or not new_password or not confirm_password:
            return False, "All fields are required"

        if new_password != confirm_password:
            return False, "New passwords do not match"

        if len(new_password) < 6:
            return False, "Password must be at least 6 characters"

        # Verify current password
        if not self.db.verify_admin(username, current_password):
            return False, "Current password is incorrect"

        # Update password
        if self.db.update_admin_password(username, new_password):
            return True, "Password changed successfully"
        else:
            return False, "Failed to update password"

    # ==================== CUSTOMER AUTHENTICATION ====================

    def register_or_login_customer(self, customer_data: Dict) -> Tuple[bool, str]:
        """
        Register new customer or login existing one
        Returns: (success: bool, message: str)
        """
        phone = customer_data.get('phone', '').strip()
        name = customer_data.get('name', '').strip()

        if not phone:
            return False, "Phone number is required"

        if not name:
            return False, "Name is required"

        # Validate phone (Indian format)
        import re
        if not re.match(r'^[6-9]\d{9}$', phone.replace(' ', '').replace('+91', '')):
            return False, "Please enter a valid 10-digit phone number"

        # Check if customer exists
        existing = self.db.get_customer_by_phone(phone)

        if existing:
            # Update customer info
            self.db.update_customer(existing['id'], customer_data)
            customer_id = existing['id']
            message = "Welcome back!"
        else:
            # Create new customer
            customer_id = self.db.add_customer(customer_data)
            message = "Account created successfully!"

        # Set session
        st.session_state['customer_id'] = customer_id
        st.session_state['customer_phone'] = phone
        st.session_state['customer_name'] = name

        return True, message

    def get_customer_id(self) -> Optional[int]:
        """Get logged in customer ID"""
        return st.session_state.get('customer_id')

    def get_customer_phone(self) -> Optional[str]:
        """Get logged in customer phone"""
        return st.session_state.get('customer_phone')

    def get_customer_name(self) -> Optional[str]:
        """Get logged in customer name"""
        return st.session_state.get('customer_name')

    def is_customer_logged_in(self) -> bool:
        """Check if customer is logged in"""
        return st.session_state.get('customer_phone') is not None

    def customer_logout(self):
        """Process customer logout"""
        st.session_state['customer_id'] = None
        st.session_state['customer_phone'] = None
        st.session_state['customer_name'] = None
        return True

    def get_customer_info(self) -> Optional[Dict]:
        """Get current customer info from database"""
        phone = self.get_customer_phone()
        if phone:
            return self.db.get_customer_by_phone(phone)
        return None

    def update_customer_info(self, customer_data: Dict) -> Tuple[bool, str]:
        """Update customer information"""
        customer_id = self.get_customer_id()
        if not customer_id:
            return False, "Customer not logged in"

        if self.db.update_customer(customer_id, customer_data):
            # Update session
            if 'name' in customer_data:
                st.session_state['customer_name'] = customer_data['name']
            if 'phone' in customer_data:
                st.session_state['customer_phone'] = customer_data['phone']
            return True, "Information updated successfully"
        return False, "Failed to update information"

    # ==================== SESSION MANAGEMENT ====================

    def clear_session(self):
        """Clear all session data"""
        keys_to_clear = [
            'is_admin', 'admin_username', 'admin_login_time',
            'customer_id', 'customer_phone', 'customer_name'
        ]
        for key in keys_to_clear:
            if key in st.session_state:
                del st.session_state[key]

    def get_session_info(self) -> Dict:
        """Get current session information"""
        return {
            'is_admin': self.is_admin_logged_in(),
            'admin_username': self.get_admin_username(),
            'customer_id': self.get_customer_id(),
            'customer_phone': self.get_customer_phone(),
            'customer_name': self.get_customer_name()
        }


class AdminAuthUI:
    """UI components for admin authentication"""

    def __init__(self, auth_manager: AuthManager):
        self.auth = auth_manager

    def render_login_form(self) -> bool:
        """Render admin login form"""
        st.subheader("Admin Login")

        with st.form("admin_login_form"):
            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                if self.auth.admin_login(username, password):
                    st.success("Login successful!")
                    st.rerun()
                    return True

        # Show default credentials hint
        st.info("Default credentials: admin / admin123")

        return False

    def render_change_password(self):
        """Render change password form"""
        st.subheader("Change Password")

        with st.form("change_password_form"):
            current_password = st.text_input(
                "Current Password",
                type="password"
            )
            new_password = st.text_input(
                "New Password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm New Password",
                type="password"
            )

            submitted = st.form_submit_button("Change Password")

            if submitted:
                success, message = self.auth.change_admin_password(
                    current_password, new_password, confirm_password
                )
                if success:
                    st.success(message)
                else:
                    st.error(message)


class CustomerAuthUI:
    """UI components for customer authentication"""

    def __init__(self, auth_manager: AuthManager):
        self.auth = auth_manager

    def render_login_form(self, embedded: bool = False) -> bool:
        """Render customer login form"""
        if embedded:
            st.subheader("Customer Details")
        else:
            st.subheader("Login / Register")

        with st.form("customer_login_form"):
            name = st.text_input(
                "Your Name *",
                placeholder="Enter your full name",
                value=self.auth.get_customer_name() or ""
            )
            phone = st.text_input(
                "Phone Number *",
                placeholder="10-digit mobile number",
                value=self.auth.get_customer_phone() or "",
                max_chars=10
            )
            email = st.text_input(
                "Email (Optional)",
                placeholder="your@email.com",
                value=""
            )

            submitted = st.form_submit_button("Continue", use_container_width=True)

            if submitted:
                customer_data = {
                    'name': name,
                    'phone': phone,
                    'email': email
                }
                success, message = self.auth.register_or_login_customer(customer_data)
                if success:
                    if embedded:
                        st.toast(message)
                    else:
                        st.success(message)
                    return True
                else:
                    st.error(message)

        return False

    def render_customer_profile(self):
        """Render customer profile section"""
        customer = self.auth.get_customer_info()

        if not customer:
            st.warning("Please login to view your profile")
            return

        st.subheader("Your Profile")

        with st.form("update_profile_form"):
            name = st.text_input(
                "Name",
                value=customer.get('name', '')
            )
            phone = st.text_input(
                "Phone",
                value=customer.get('phone', ''),
                disabled=True
            )
            email = st.text_input(
                "Email",
                value=customer.get('email', '')
            )
            address = st.text_area(
                "Default Address",
                value=customer.get('address', '')
            )
            landmark = st.text_input(
                "Landmark",
                value=customer.get('landmark', '')
            )
            pincode = st.text_input(
                "Pincode",
                value=customer.get('pincode', '')
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("Update Profile", use_container_width=True)
            with col2:
                logout = st.form_submit_button("Logout", use_container_width=True)

            if submitted:
                update_data = {
                    'name': name,
                    'email': email,
                    'address': address,
                    'landmark': landmark,
                    'pincode': pincode
                }
                success, message = self.auth.update_customer_info(update_data)
                if success:
                    st.success(message)
                else:
                    st.error(message)

            if logout:
                self.auth.customer_logout()
                st.success("Logged out successfully")
                st.rerun()


# Initialize auth manager
auth_manager = AuthManager()
admin_auth_ui = AdminAuthUI(auth_manager)
customer_auth_ui = CustomerAuthUI(auth_manager)


# ==================== DECORATOR FOR ADMIN PROTECTION ====================

def admin_required(func):
    """Decorator to require admin authentication"""
    def wrapper(*args, **kwargs):
        if not auth_manager.is_admin_logged_in():
            st.warning("Please login as admin to access this page")
            admin_auth_ui.render_login_form()
            return None
        return func(*args, **kwargs)
    return wrapper


def customer_required(func):
    """Decorator to require customer authentication"""
    def wrapper(*args, **kwargs):
        if not auth_manager.is_customer_logged_in():
            st.warning("Please login to continue")
            customer_auth_ui.render_login_form()
            return None
        return func(*args, **kwargs)
    return wrapper
