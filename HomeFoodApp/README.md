# Home Kitchen - Home Food Ordering Application

A complete, production-ready Streamlit web application for a home food ordering business with a modern, responsive UI and comprehensive admin panel.

## Features

### Customer Features
- **Home Page**: Hero banner, today's specials, popular items, categories, customer reviews
- **Menu Page**: Food cards with images, filters (Veg/Non-Veg, Categories), search, sorting
- **Cart System**: Add/remove items, quantity management, coupon codes, order summary
- **Checkout**: Customer details, delivery address, payment options
- **Payment**: Cash on Delivery, UPI, QR Code payment with dynamic generation
- **Order Tracking**: Real-time status updates with timeline
- **Contact Page**: Business info, contact form, feedback system

### Admin Features
- **Dashboard**: Today's orders, revenue, statistics, quick actions
- **Food Management**: Add/Edit/Delete foods, upload images, set prices, offers
- **Order Management**: View orders, update status, assign delivery, payment tracking
- **Settings**: Fully customizable without coding
  - Business name, logo, banner
  - Contact details, social media links
  - Delivery settings, charges, areas
  - Payment settings, UPI ID
  - Operating hours
- **Coupons**: Create and manage discount codes
- **Reviews**: Customer feedback management

### Payment Integration
- Cash on Delivery (COD)
- UPI Payment
- QR Code Payment (dynamically generated)

### Delivery Partners (Ready for Integration)
- Porter
- Dunzo
- Uber Direct
- Shadowfax

## Technology Stack

- **Frontend**: Streamlit
- **Database**: SQLite
- **Image Processing**: Pillow
- **QR Generation**: qrcode
- **Additional**: pandas, bcrypt, streamlit-option-menu, streamlit-extras

## Installation

1. **Clone or download the repository**

2. **Install dependencies**:
```bash
cd HomeFoodApp
pip install -r requirements.txt
```

3. **Initialize sample data** (optional but recommended for testing):
```bash
python sample_data.py
```

4. **Run the application**:
```bash
streamlit run app.py
```

## Project Structure

```
HomeFoodApp/
├── app.py                 # Main application entry point
├── database.py           # SQLite database operations
├── auth.py               # Authentication module
├── payment.py            # Payment processing & QR generation
├── delivery.py           # Delivery partner adapters
├── admin.py              # Admin panel functionality
├── utils.py              # Utility functions & CSS styles
├── sample_data.py        # Sample data initialization
├── requirements.txt      # Python dependencies
│
├── database/
│   └── food.db          # SQLite database (auto-created)
│
├── assets/
│   ├── logo.png         # Business logo (configurable)
│   └── banner.jpg       # Hero banner (configurable)
│
├── food_images/         # Uploaded food images
│
└── pages/
    ├── Home.py           # Home page
    ├── Menu.py           # Menu page
    ├── Cart.py           # Shopping cart
    ├── Checkout.py       # Checkout process
    ├── Track_Order.py    # Order tracking
    └── Contact.py        # Contact page
```

## Admin Access

**Default Credentials:**
- Username: `admin`
- Password: `admin123`

**Important:** Change the admin password from the admin panel after first login!

## Configuration

All settings can be modified from the Admin Panel:

### Business Settings
- Business name and tagline
- Logo and banner images
- Business address and email
- About section

### Contact Settings
- Phone number
- WhatsApp number
- Instagram, Facebook links

### Delivery Settings
- Delivery charges
- Free delivery threshold
- Minimum order amount
- Delivery areas
- Maximum delivery distance

### Payment Settings
- UPI ID for QR payments
- GST percentage
- Service/packing charges
- Currency symbol

### Operating Hours
- Opening and closing times

## Sample Coupons

| Code | Discount | Min Order |
|------|----------|-----------|
| WELCOME10 | 10% off | Rs.200 |
| SAVE50 | Rs.50 off | Rs.300 |
| FIRSTORDER | 15% off | Rs.150 |
| WEEKEND20 | 20% off | Rs.500 |

## Database Tables

- **foods**: Food items with details, pricing, and availability
- **orders**: Customer orders with status tracking
- **customers**: Customer information
- **payments**: Payment records with QR codes
- **settings**: Business configuration
- **delivery**: Delivery tracking
- **reviews**: Customer reviews and ratings
- **coupons**: Discount codes
- **admin_users**: Admin authentication
- **notifications**: System notifications
- **favorites**: Customer favorites

## Key Features Explained

### Dynamic QR Code Generation
QR codes are generated dynamically using the UPI ID stored in settings. When a customer selects QR payment:
1. QR code is generated with UPI link
2. Amount and transaction ID are embedded
3. Customer scans and pays
4. Order is confirmed on payment completion

### Delivery Integration Architecture
The delivery module uses an adapter pattern:
```python
from delivery import DeliveryAdapterFactory

# Get Porter delivery provider
porter = DeliveryAdapterFactory.get_provider('porter')

# Create delivery
result = porter.create_delivery(order_data)

# Track delivery
tracking = porter.track_delivery(delivery_id)
```

Each provider class has placeholder methods ready for real API integration.

### Theme Support
The application supports both light and dark modes with CSS variables for consistent styling.

## Customization

### Adding New Food Categories
Categories are stored in the database. You can filter by any category name.

### Adding New Payment Methods
Extend `payment.py` with new payment method classes following the existing pattern.

### Adding New Delivery Partners
Create a new class in `delivery.py` extending `DeliveryProviderBase`:
```python
class NewDeliveryProvider(DeliveryProviderBase):
    PROVIDER_NAME = "New Provider"
    PROVIDER_LOGO = "🚚"

    def create_delivery(self, order_data):
        # Implement API integration
        pass
```

## Security Features

- Passwords stored with bcrypt hashing
- SQL injection protection through parameterized queries
- XSS protection through input sanitization
- Session-based authentication

## Browser Support

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Troubleshooting

### Database errors
Delete `database/food.db` and run `sample_data.py` to recreate.

### Image upload issues
Ensure `assets/` and `food_images/` directories exist and are writable.

### Payment QR not showing
Check that `qrcode` package is installed and UPI ID is configured in settings.

## License

This project is for demonstration purposes. Feel free to use and modify for your own food ordering business.

## Support

For issues or feature requests, please contact the developer.

---

**Built with❤️ using Streamlit**
