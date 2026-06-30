"""
Contact Page for Home Food Ordering Application
Displays contact information, contact form, social media links, and business location.
"""

import streamlit as st
from database import Database
from utils import (
    ICONS, format_time, get_business_hours_status
)
from datetime import datetime


def render():
    """Render the contact page"""
    db = Database()
    settings = db.get_all_settings()

    st.title(f"{ICONS['contact']} Contact Us")

    # Hero section
    render_contact_hero(settings)

    # Contact cards
    render_contact_cards(settings)

    # Business hours
    render_business_hours(settings)

    # Contact form
    render_contact_form(db)

    # Map and location
    render_location_section(settings)

    # Reviews section
    render_feedback_section(db)

    # Footer
    render_contact_footer(settings)


def render_contact_hero(settings):
    """Render contact hero section"""
    business_name = settings.get('business_name', 'Home Kitchen')
    tagline = settings.get('business_tagline', 'Delicious Home-Cooked Food')

    # Use a nice Pexels image for the contact header
    hero_url = "https://images.pexels.com/photos/3184291/pexels-photo-3184291.jpeg?auto=compress&cs=tinysrgb&w=800"

    st.markdown(f'''
    <div style="position: relative; border-radius: 20px; overflow: hidden;
                text-align: center; color: white; margin-bottom: 2rem;">
        <img src="{hero_url}" style="width: 100%; height: 250px; object-fit: cover; display: block;">
        <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0;
                    background: linear-gradient(135deg, rgba(255,107,53,0.9), rgba(229,90,43,0.95));">
        </div>
        <div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);">
            <h1 style="font-size: 2.5rem; margin: 0; text-shadow: 2px 4px 10px rgba(0,0,0,0.2);">
                {business_name}
            </h1>
            <p style="font-size: 1.1rem; margin: 0.75rem 0 0 0; opacity: 0.95;">
                {tagline}
            </p>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_contact_cards(settings):
    """Render contact method cards"""
    phone = settings.get('phone_number', '+91 9876543210')
    whatsapp = settings.get('whatsapp_number', '+919876543210')
    email = settings.get('business_email', 'order@homekitchen.com')
    address = settings.get('business_address', '123, Food Street, City Center')
    instagram = settings.get('instagram_link', '')
    facebook = settings.get('facebook_link', '')

    col1, col2, col3 = st.columns(3)

    with col1:
        # Phone card
        st.markdown(f'''
        <a href="tel:{phone}" style="text-decoration: none;">
            <div style="background: linear-gradient(135deg, #ff6b35, #e55a2b);
                        color: white; padding: 2rem; border-radius: 20px; text-align: center;
                        box-shadow: 0 4px 20px rgba(255,107,53,0.3); margin-bottom: 1.5rem;
                        transition: all 0.3s ease;">
                <div style="font-size: 3rem; margin-bottom: 0.75rem; "> {ICONS['phone']}</div>
                <h3 style="margin: 0 0 0.5rem 0;"> call Us</h3>
                <p style="margin: 0; opacity: 0.9;">{phone}</p>
            </div>
        </a>
        ''', unsafe_allow_html=True)

    with col2:
        # WhatsApp card
        if whatsapp:
            st.markdown(f'''
            <a href="https://wa.me/{whatsapp.replace("+", "").replace(" ", "")}" target="_blank"
               style="text-decoration: none;">
                <div style="background: #25D366; color: white; padding: 2rem;
                            border-radius: 20px; text-align: center;
                            box-shadow: 0 4px 20px rgba(37,211,102,0.3); margin-bottom: 1.5rem;
                            transition: all 0.3s ease;">
                    <div style="font-size: 3rem; margin-bottom: 0.75rem;"> {ICONS['whatsapp']}</div>
                    <h3 style="margin: 0 0 0.5rem 0;"> WhatsApp</h3>
                    <p style="margin: 0; opacity: 0.9;">Chat with us</p>
                </div>
            </a>
            ''', unsafe_allow_html=True)

    with col3:
        # Email card
        if email:
            st.markdown(f'''
            <a href="mailto:{email}" style="text-decoration: none;">
                <div style="background: linear-gradient(135deg, #74b9ff, #0984e3);
                            color: white; padding: 2rem; border-radius: 20px; text-align: center;
                            box-shadow: 0 4px 20px rgba(116,185,255,0.3); margin-bottom: 1.5rem;
                            transition: all 0.3s ease;">
                    <div style="font-size: 3rem; margin-bottom: 0.75rem;"> {ICONS['email']}</div>
                    <h3 style="margin: 0 0 0.5rem 0;"> Email</h3>
                    <p style="margin: 0; opacity: 0.9;">{email}</p>
                </div>
            </a>
            ''', unsafe_allow_html=True)

    # Social media links
    st.markdown("### Follow Us")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if instagram:
            st.link_button(
                f"{ICONS['instagram']} Instagram",
                instagram,
                use_container_width=True
            )

    with col2:
        if facebook:
            st.link_button(
                f"👍 Facebook",
                facebook,
                use_container_width=True
            )


def render_business_hours(settings):
    """Render business hours section"""
    opening = settings.get('opening_time', '09:00')
    closing = settings.get('closing_time', '22:00')

    is_open, hours_msg = get_business_hours_status(opening, closing)
    status_color = '#00b894' if is_open else '#d63031'

    st.markdown("---")
    st.subheader(f"{ICONS['clock']} Business Hours")

    col1, col2 = st.columns([2, 1])

    with col1:
        # Hours display
        st.markdown(f'''
        <div style="background: white; border-radius: 20px; padding: 2rem;
                    box-shadow: 0 4px 20px rgba(0,0,0,0.06); border: 1px solid #f0f0f0;">
            <div style="display: flex; justify-content: space-between; align-items: center;
                        gap: 2rem; flex-wrap: wrap;">
                <div>
                    <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 1rem;">
                        <div style="width: 15px; height: 15px; border-radius: 50%;
                                    background: {status_color}; animation: pulse 2s infinite;"></div>
                        <span style="font-size: 1.1rem; font-weight: 600; color: {status_color};">
                            {hours_msg}
                        </span>
                    </div>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr style="padding: 0.75rem 0;">
                            <td style="padding: 0.75rem 0; color: #636e72;">Monday - Sunday</td>
                            <td style="padding: 0.75rem 0; font-weight: 500; text-align: right;">
                                {format_time(opening)} - {format_time(closing)}
                            </td>
                        </tr>
                    </table>
                </div>
                <div style="text-align: center; padding: 1rem; background: {'#00b89420' if is_open else '#d6303120'};
                            border-radius: 16px;">
                    <div style="font-size: 3rem;"> {'🏪' if is_open else '🔴'}</div>
                    <p style="margin: 0.5rem 0 0 0; font-weight: 500; color: {status_color};">
                        {'Open!' if is_open else 'Closed'}
                    </p>
                </div>
            </div>
        </div>
        ''', unsafe_allow_html=True)

    with col2:
        # Quick info
        st.markdown(f'''
        <div style="background: #f8f9fa; border-radius: 16px; padding: 1.5rem;
                    border: 1px solid #f0f0f0;">
            <h4 style="margin-top: 0; color: #2d3436;">Quick Info</h4>
            <p style="margin: 0.5rem 0; color: #636e72; font-size: 0.9rem;">
                {ICONS['timer']} Est. Delivery: {settings.get('estimated_delivery_time', 45)} mins
            </p>
            <p style="margin: 0.5rem 0; color: #636e72; font-size: 0.9rem;">
                {ICONS['food']} Min Order: {format_price(float(settings.get('minimum_order_amount', 100)))}
            </p>
            <p style="margin: 0.5rem 0; color: #636e72; font-size: 0.9rem;">
                {ICONS['delivery']} Free Above: {format_price(float(settings.get('free_delivery_above', 500)))}
            </p>
        </div>
        ''', unsafe_allow_html=True)


def render_contact_form(db):
    """Render contact form"""
    st.markdown("---")
    st.subheader(f"{ICONS['email']} Send us a Message")

    col1, col2 = st.columns([2, 1])

    with col1:
        with st.form("contact_form"):
            name = st.text_input(
                "Your Name",
                placeholder="Enter your name"
            )

            phone = st.text_input(
                "Phone Number",
                placeholder="Your phone number"
            )

            email = st.text_input(
                "Email (Optional)",
                placeholder="your@email.com"
            )

            subject = st.selectbox(
                "Subject",
                ['General Inquiry', 'Order Related', 'Feedback', 'Complaint', 'Partnership', 'Other']
            )

            message = st.text_area(
                "Your Message",
                placeholder="Type your message here...",
                height=150
            )

            col_a, col_b = st.columns([1, 2])
            with col_a:
                submitted = st.form_submit_button("Send Message", type="primary", use_container_width=True)
            with col_b:
                if st.form_submit_button("Clear", use_container_width=True):
                    st.rerun()

            if submitted:
                if not name or not phone or not message:
                    st.error("Please fill in all required fields")
                else:
                    # Store message as notification
                    db.add_notification(
                        f"Contact Form: {subject}",
                        f"From: {name} ({phone})\nEmail: {email}\n\n{message}",
                        'contact'
                    )

                    st.success("Message sent successfully! We'll get back to you soon.")

    with col2:
        # FAQ quick links
        st.markdown(f'''
        <div style="background: white; border-radius: 16px; padding: 1.5rem;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.06); border: 1px solid #f0f0f0;">
            <h4 style="margin-top: 0; color: #2d3436;">Frequently Asked</h4>

            <div style="margin-bottom: 1rem; padding-bottom: 1rem; border-bottom: 1px solid #f0f0f0;">
                <p style="margin: 0; color: #2d3436; font-weight: 500;"> {ICONS['delivery']} Delivery Areas</p>
                <p style="margin: 0.5rem 0 0 0; color: #636e72; font-size: 0.9rem;">
                    {settings.get('delivery_areas', 'All areas')}
                </p>
            </div>

            <div style="margin-bottom: 1rem; padding-bottom: 1rem; border-bottom: 1px solid #f0f0f0;">
                <p style="margin: 0; color: #2d3436; font-weight: 500;"> {ICONS['payment']} Payment Methods</p>
                <p style="margin: 0.5rem 0 0 0; color: #636e72; font-size: 0.9rem;">
                    COD, UPI, QR Code
                </p>
            </div>

            <div style="margin-bottom: 1rem;">
                <p style="margin: 0; color: #2d3436; font-weight: 500;"> {ICONS['timer']} Preparation Time</p>
                <p style="margin: 0.5rem 0 0 0; color: #636e72; font-size: 0.9rem;">
                    30-45 minutes average
                </p>
            </div>
        </div>
        ''', unsafe_allow_html=True)


def render_location_section(settings):
    """Render location and map section"""
    address = settings.get('business_address', '123, Food Street, City Center')

    st.markdown("---")
    st.subheader(f"{ICONS['location']} Our Location")

    col1, col2 = st.columns([2, 1])

    with col1:
        # Embedded map (placeholder - would need actual coordinates)
        st.markdown(f'''
        <div style="background: #f0f0f0; border-radius: 20px; height: 350px;
                    display: flex; align-items: center; justify-content: center;
                    position: relative; overflow: hidden;">
            <!-- Placeholder for map -->
            <div style="text-align: center; color: #636e72;">
                <div style="font-size: 4rem; margin-bottom: 0.5rem;"> 🗺️</div>
                <p style="margin: 0; font-size: 1.1rem;"> {address}</p>
                <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">
                    View on Google Maps
                </p>
            </div>
        </div>
        ''', unsafe_allow_html=True)

    with col2:
        # Address details
        st.markdown(f'''
        <div style="background: white; border-radius: 16px; padding: 1.5rem;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.06); border: 1px solid #f0f0f0;">
            <h4 style="margin-top: 0; color: #2d3436; margin-bottom: 1rem;">
                Address
            </h4>
            <p style="color: #636e72; line-height: 1.6; margin-bottom: 1.5rem;">
                {address}
            </p>

            <hr style="border: none; border-top: 1px dashed #dfe6e9; margin: 1.5rem 0;">

            <h4 style="margin-top: 0; color: #2d3436; margin-bottom: 1rem;">
                Landmarks
            </h4>
            <ul style="color: #636e72; padding-left: 1.5rem; margin: 0;">
                <li style="margin-bottom: 0.5rem;">Near Main Market</li>
                <li style="margin-bottom: 0.5rem;">Opposite City Park</li>
                <li>Beside Metro Station</li>
            </ul>
        </div>
        ''', unsafe_allow_html=True)

        # Get directions button
        if st.button(" Get Directions", use_container_width=True, type="primary"):
            st.toast("Opening Google Maps...")


def render_feedback_section(db):
    """Render feedback/review submission section"""
    st.markdown("---")
    st.subheader(f"{ICONS['star']} Leave Feedback")

    with st.form("feedback_form"):
        col1, col2, col3 = st.columns(3)

        with col1:
            name = st.text_input(
                "Your Name",
                placeholder="Enter your name"
            )

        with col2:
            phone = st.text_input(
                "Phone Number",
                placeholder="Your phone number"
            )

        with col3:
            order_id = st.text_input(
                "Order ID (Optional)",
                placeholder="e.g., ORD20240115ABC"
            )

        # Rating
        rating = st.slider(
            "Rate your experience",
            min_value=1,
            max_value=5,
            value=5,
            step=1
        )

        # Stars display
        st.markdown(f"{'⭐' * rating} ({rating}/5)")

        feedback = st.text_area(
            "Your Feedback",
            placeholder="Tell us about your experience...",
            height=100
        )

        submitted = st.form_submit_button("Submit Feedback", type="primary")

        if submitted:
            if not name or not feedback:
                st.error("Please fill in your name and feedback")
            else:
                review_data = {
                    'customer_name': name,
                    'customer_phone': phone,
                    'rating': rating,
                    'review_text': feedback,
                    'order_id': order_id if order_id else None
                }
                db.add_review(review_data)
                st.success("Thank you for your feedback! We appreciate it.")
                st.balloons()


def render_contact_footer(settings):
    """Render contact page footer"""
    business_name = settings.get('business_name', 'Home Kitchen')
    address = settings.get('business_address', '')
    phone = settings.get('phone_number', '')
    email = settings.get('business_email', '')

    st.markdown("---")

    st.markdown(f'''
    <div style="background: linear-gradient(135deg, #2d3436, #1a1a2e);
                color: white; border-radius: 20px; padding: 2.5rem; text-align: center;
                margin-top: 2rem;">
        <h2 style="margin-bottom: 0.5rem;"> We'd love to hear from you!</h2>
        <p style="margin-bottom: 1.5rem; opacity: 0.9;">
            {business_name} is always here to serve you better
        </p>
        <div style="display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap;">
            <div>
                <p style="color: #ff6b35; margin-bottom: 0.25rem;"> Call</p>
                <p style="margin: 0;">{phone}</p>
            </div>
            <div>
                <p style="color: #ff6b35; margin-bottom: 0.25rem;"> Email</p>
                <p style="margin: 0;">{email}</p>
            </div>
            <div>
                <p style="color: #ff6b35; margin-bottom: 0.25rem;"> Visit</p>
                <p style="margin: 0;">{address}</p>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


if __name__ == "__main__":
    render()
