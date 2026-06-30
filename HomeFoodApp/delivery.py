"""
Delivery Module for Home Food Ordering Application
Provides delivery adapter classes for various delivery providers.
Architecture allows easy future integration with real APIs.
"""

import streamlit as st
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import json
import random
import string
from database import Database


class DeliveryProviderBase(ABC):
    """
    Abstract base class for all delivery providers.
    Each provider must implement these methods for real API integration.
    """

    PROVIDER_NAME = "Base Provider"
    PROVIDER_LOGO = "🚚"

    def __init__(self, api_key: str = None, api_secret: str = None, base_url: str = None):
        """Initialize delivery provider with API credentials"""
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.is_configured = bool(api_key and api_secret)

    @abstractmethod
    def create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """
        Create a delivery request
        Returns: {
            'success': bool,
            'delivery_id': str,
            'estimated_time': str,
            'driver_name': str (if assigned),
            'driver_phone': str (if assigned),
            'tracking_url': str,
            'fee': float,
            'message': str
        }
        """
        pass

    @abstractmethod
    def cancel_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """
        Cancel an existing delivery
        Returns: {
            'success': bool,
            'message': str
        }
        """
        pass

    @abstractmethod
    def track_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """
        Track delivery status
        Returns: {
            'status': str,
            'location': dict (lat, lng),
            'eta_minutes': int,
            'driver_name': str,
            'driver_phone': str,
            'tracking_url': str
        }
        """
        pass

    @abstractmethod
    def estimate_price(self, pickup: Dict, dropoff: Dict) -> Dict[str, Any]:
        """
        Estimate delivery price
        Returns: {
            'fee': float,
            'currency': str,
            'estimated_time': str,
            'distance_km': float
        }
        """
        pass

    @abstractmethod
    def update_delivery(self, delivery_id: str, updates: Dict) -> Dict[str, Any]:
        """
        Update delivery details (address, instructions, etc.)
        Returns: {
            'success': bool,
            'message': str
        }
        """
        pass


class PorterDelivery(DeliveryProviderBase):
    """
    Porter delivery integration.
    Portal: https://porter.in
    API Documentation: https://porter.in/api-docs
    """

    PROVIDER_NAME = "Porter"
    PROVIDER_LOGO = "📦"

    def __init__(self, api_key: str = None, api_secret: str = None):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url="https://porter.in/api/v1"
        )

    def create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """
        Create Porter delivery
        Real Implementation:
            headers = {'Authorization': f'Bearer {self.api_key}'}
            payload = {
                'pickup_address': order_data['pickup'],
                'drop_address': order_data['dropoff'],
                'order_details': order_data['items']
            }
            response = requests.post(f'{self.base_url}/deliveries', headers=headers, json=payload)
            return response.json()
        """
        if not self.is_configured:
            return self._mock_create_delivery(order_data)

        # Placeholder for real API integration
        return self._mock_create_delivery(order_data)

    def _mock_create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """Mock implementation for development"""
        delivery_id = f"PTR{datetime.now().strftime('%Y%m%d%H%M%S')}"
        return {
            'success': True,
            'delivery_id': delivery_id,
            'estimated_time': f"{random.randint(30, 60)} mins",
            'driver_name': 'Driver Assigned Shortly',
            'driver_phone': 'N/A',
            'tracking_url': f"https://porter.in/track/{delivery_id}",
            'fee': random.uniform(30, 80),
            'message': 'Delivery request created successfully'
        }

    def cancel_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """
        Cancel Porter delivery
        Real Implementation:
            response = requests.delete(f'{self.base_url}/deliveries/{delivery_id}')
            return response.json()
        """
        return {
            'success': True,
            'message': f'Delivery {delivery_id} cancelled successfully'
        }

    def track_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """
        Track Porter delivery
        Real Implementation:
            response = requests.get(f'{self.base_url}/deliveries/{delivery_id}/track')
            return response.json()
        """
        statuses = ['Order Assigned', 'Driver on the way', 'Picked up', 'Out for delivery', 'Delivered']
        status_idx = random.randint(0, len(statuses) - 1)

        return {
            'status': 'Out for Delivery',
            'location': {'lat': 12.9716, 'lng': 77.5946},
            'eta_minutes': random.randint(10, 45),
            'driver_name': 'Ramesh Kumar',
            'driver_phone': '+91 98765 43210',
            'tracking_url': f"https://porter.in/track/{delivery_id}"
        }

    def estimate_price(self, pickup: Dict, dropoff: Dict) -> Dict[str, Any]:
        """
        Estimate Porter delivery price
        Real Implementation:
            payload = {'pickup': pickup, 'dropoff': dropoff}
            response = requests.post(f'{self.base_url}/estimate', json=payload)
            return response.json()
        """
        return {
            'fee': round(random.uniform(30, 100), 2),
            'currency': 'INR',
            'estimated_time': '30-45 mins',
            'distance_km': round(random.uniform(2, 8), 1)
        }

    def update_delivery(self, delivery_id: str, updates: Dict) -> Dict[str, Any]:
        """Update Porter delivery"""
        return {
            'success': True,
            'message': f'Delivery {delivery_id} updated successfully'
        }


class DunzoDelivery(DeliveryProviderBase):
    """
    Dunzo delivery integration.
    Portal: https://www.dunzo.com
    API Documentation: https://developers.dunzo.com
    """

    PROVIDER_NAME = "Dunzo"
    PROVIDER_LOGO = "🟢"

    def __init__(self, api_key: str = None, api_secret: str = None):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url="https://api.dunzo.com/v1"
        )

    def create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """
        Create Dunzo delivery
        Real Implementation:
            headers = {'Authorization': f'Bearer {self.api_key}'}
            payload = {
                'pickup_details': order_data['pickup'],
                'drop_details': order_data['dropoff'],
                'package_description': order_data.get('items_desc', 'Food Package')
            }
            response = requests.post(f'{self.base_url}/tasks', headers=headers, json=payload)
            return response.json()
        """
        if not self.is_configured:
            return self._mock_create_delivery(order_data)

        return self._mock_create_delivery(order_data)

    def _mock_create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """Mock implementation for development"""
        delivery_id = f"DUN{datetime.now().strftime('%Y%m%d%H%M%S')}"
        return {
            'success': True,
            'delivery_id': delivery_id,
            'estimated_time': f"{random.randint(25, 50)} mins",
            'driver_name': 'Suresh P',
            'driver_phone': '+91 87654 32109',
            'tracking_url': f"https://dunzo.com/track/{delivery_id}",
            'fee': random.uniform(35, 90),
            'message': 'Dunzo delivery partner assigned'
        }

    def cancel_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """Cancel Dunzo delivery"""
        return {
            'success': True,
            'message': f'Delivery {delivery_id} cancelled'
        }

    def track_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """Track Dunzo delivery"""
        return {
            'status': 'Out for Delivery',
            'location': {'lat': 12.9352, 'lng': 77.6245},
            'eta_minutes': random.randint(15, 40),
            'driver_name': 'Mohammed Ali',
            'driver_phone': '+91 88776 55443',
            'tracking_url': f"https://dunzo.com/track/{delivery_id}"
        }

    def estimate_price(self, pickup: Dict, dropoff: Dict) -> Dict[str, Any]:
        """Estimate Dunzo delivery price"""
        return {
            'fee': round(random.uniform(40, 120), 2),
            'currency': 'INR',
            'estimated_time': '25-40 mins',
            'distance_km': round(random.uniform(1.5, 7), 1)
        }

    def update_delivery(self, delivery_id: str, updates: Dict) -> Dict[str, Any]:
        """Update Dunzo delivery"""
        return {
            'success': True,
            'message': f'Delivery {delivery_id} updated'
        }


class UberDirectDelivery(DeliveryProviderBase):
    """
    Uber Direct delivery integration.
    Portal: https://www.uber.com/business/direct
    API Documentation: https://developer.uber.com/docs/direct
    """

    PROVIDER_NAME = "Uber Direct"
    PROVIDER_LOGO = "🚗"

    def __init__(self, api_key: str = None, client_id: str = None, client_secret: str = None):
        super().__init__(
            api_key=api_key,
            api_secret=client_secret,
            base_url="https://api.uber.com/v1/deliveries"
        )
        self.client_id = client_id

    def create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """
        Create Uber Direct delivery
        Real Implementation:
            headers = {'Authorization': f'Bearer {self.api_key}'}
            payload = {
                'pickup': {'latitude': order_data['pickup']['lat'], 'longitude': order_data['pickup']['lng']},
                'dropoff': {'latitude': order_data['dropoff']['lat'], 'longitude': order_data['dropoff']['lng']},
                'items': []
            }
            response = requests.post(self.base_url, headers=headers, json=payload)
            return response.json()
        """
        if not self.is_configured:
            return self._mock_create_delivery(order_data)

        return self._mock_create_delivery(order_data)

    def _mock_create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """Mock implementation for development"""
        delivery_id = f"UBR{datetime.now().strftime('%Y%m%d%H%M%S')}"
        return {
            'success': True,
            'delivery_id': delivery_id,
            'estimated_time': f"{random.randint(20, 45)} mins",
            'driver_name': 'Assigning driver...',
            'driver_phone': 'N/A',
            'tracking_url': f"https://m.uber.com/track/{delivery_id}",
            'fee': random.uniform(45, 110),
            'message': 'Uber Direct delivery created'
        }

    def cancel_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """Cancel Uber Direct delivery"""
        return {
            'success': True,
            'message': f'Delivery {delivery_id} cancelled'
        }

    def track_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """Track Uber Direct delivery"""
        return {
            'status': 'Partner en route',
            'location': {'lat': 12.9816, 'lng': 77.5946},
            'eta_minutes': random.randint(12, 35),
            'driver_name': 'Arun Sharma',
            'driver_phone': '+91 99887 66554',
            'tracking_url': f"https://m.uber.com/track/{delivery_id}"
        }

    def estimate_price(self, pickup: Dict, dropoff: Dict) -> Dict[str, Any]:
        """Estimate Uber Direct delivery price"""
        return {
            'fee': round(random.uniform(50, 130), 2),
            'currency': 'INR',
            'estimated_time': '20-35 mins',
            'distance_km': round(random.uniform(2, 10), 1)
        }

    def update_delivery(self, delivery_id: str, updates: Dict) -> Dict[str, Any]:
        """Update Uber Direct delivery"""
        return {
            'success': True,
            'message': f'Delivery {delivery_id} updated'
        }


class ShadowfaxDelivery(DeliveryProviderBase):
    """
    Shadowfax delivery integration.
    Portal: https://www.shadowfax.in
    API Documentation: https://shadowfax.in/docs/api
    """

    PROVIDER_NAME = "Shadowfax"
    PROVIDER_LOGO = "🚀"

    def __init__(self, api_key: str = None, api_secret: str = None):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url="https://api.shadowfax.in/v2"
        )

    def create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """
        Create Shadowfax delivery
        Real Implementation:
            headers = {'Authorization': f'Token {self.api_key}'}
            payload = {
                'pickup': order_data['pickup'],
                'drop': order_data['dropoff'],
                'order_info': order_data.get('items', [])
            }
            response = requests.post(f'{self.base_url}/orders', headers=headers, json=payload)
            return response.json()
        """
        if not self.is_configured:
            return self._mock_create_delivery(order_data)

        return self._mock_create_delivery(order_data)

    def _mock_create_delivery(self, order_data: Dict) -> Dict[str, Any]:
        """Mock implementation for development"""
        delivery_id = f"SFX{datetime.now().strftime('%Y%m%d%H%M%S')}"
        return {
            'success': True,
            'delivery_id': delivery_id,
            'estimated_time': f"{random.randint(30, 55)} mins",
            'driver_name': 'Pending assignment',
            'driver_phone': 'N/A',
            'tracking_url': f"https://shadowfax.in/track/{delivery_id}",
            'fee': random.uniform(25, 75),
            'message': 'Shadowfax delivery request submitted'
        }

    def cancel_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """Cancel Shadowfax delivery"""
        return {
            'success': True,
            'message': f'Delivery {delivery_id} cancelled'
        }

    def track_delivery(self, delivery_id: str) -> Dict[str, Any]:
        """Track Shadowfax delivery"""
        return {
            'status': 'Rider assigned',
            'location': {'lat': 12.9698, 'lng': 77.7500},
            'eta_minutes': random.randint(18, 45),
            'driver_name': 'Deepak Singh',
            'driver_phone': '+91 78987 66555',
            'tracking_url': f"https://shadowfax.in/track/{delivery_id}"
        }

    def estimate_price(self, pickup: Dict, dropoff: Dict) -> Dict[str, Any]:
        """Estimate Shadowfax delivery price"""
        return {
            'fee': round(random.uniform(30, 95), 2),
            'currency': 'INR',
            'estimated_time': '30-50 mins',
            'distance_km': round(random.uniform(1.5, 6), 1)
        }

    def update_delivery(self, delivery_id: str, updates: Dict) -> Dict[str, Any]:
        """Update Shadowfax delivery"""
        return {
            'success': True,
            'message': f'Delivery {delivery_id} updated'
        }


class DeliveryAdapterFactory:
    """Factory for creating delivery provider instances"""

    PROVIDERS = {
        'porter': PorterDelivery,
        'dunzo': DunzoDelivery,
        'uber_direct': UberDirectDelivery,
        'shadowfax': ShadowfaxDelivery
    }

    @classmethod
    def get_provider(cls, provider_name: str, **credentials) -> DeliveryProviderBase:
        """
        Get a delivery provider instance

        Args:
            provider_name: Name of provider ('porter', 'dunzo', 'uber_direct', 'shadowfax')
            **credentials: API credentials for the provider

        Returns:
            DeliveryProviderBase instance
        """
        provider_class = cls.PROVIDERS.get(provider_name.lower())
        if not provider_class:
            raise ValueError(f"Unknown provider: {provider_name}")

        return provider_class(**credentials)

    @classmethod
    def get_available_providers(cls) -> list:
        """Get list of available provider names"""
        return list(cls.PROVIDERS.keys())

    @classmethod
    def get_provider_info(cls, provider_name: str) -> Dict[str, str]:
        """Get provider information"""
        provider = cls.get_provider(provider_name)
        return {
            'name': provider.PROVIDER_NAME,
            'logo': provider.PROVIDER_LOGO
        }


class DeliveryManager:
    """Manager for delivery operations"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def create_delivery_for_order(self, order_id: str, provider: str,
                                  pickup: Dict, dropoff: Dict) -> Dict[str, Any]:
        """
        Create a delivery for an order

        Args:
            order_id: Order ID
            provider: Provider name
            pickup: {'address': str, 'lat': float, 'lng': float}
            dropoff: {'address': str, 'lat': float, 'lng': float}

        Returns:
            Delivery creation result
        """
        try:
            # Get provider
            delivery_provider = DeliveryAdapterFactory.get_provider(provider)

            # Create delivery
            order_data = {
                'order_id': order_id,
                'pickup': pickup,
                'dropoff': dropoff
            }

            result = delivery_provider.create_delivery(order_data)

            if result.get('success'):
                # Save to database
                delivery_data = {
                    'order_id': order_id,
                    'provider': provider,
                    'delivery_id': result.get('delivery_id'),
                    'delivery_status': 'Created',
                    'driver_name': result.get('driver_name', ''),
                    'driver_phone': result.get('driver_phone', ''),
                    'tracking_url': result.get('tracking_url', ''),
                    'estimated_time': result.get('estimated_time', ''),
                    'delivery_fee': result.get('fee', 0)
                }
                self.db.create_delivery_record(delivery_data)

            return result

        except Exception as e:
            return {
                'success': False,
                'message': str(e)
            }

    def cancel_delivery(self, order_id: str) -> Dict[str, Any]:
        """Cancel delivery for an order"""
        try:
            # Get delivery record
            delivery = self.db.get_delivery_by_order(order_id)
            if not delivery:
                return {'success': False, 'message': 'No delivery found for order'}

            provider_name = delivery.get('provider', '').lower()
            delivery_id = delivery.get('delivery_id')

            # Get provider and cancel
            delivery_provider = DeliveryAdapterFactory.get_provider(provider_name)
            result = delivery_provider.cancel_delivery(delivery_id)

            # Update status
            if result.get('success'):
                self.db.update_delivery_status(order_id, 'Cancelled')

            return result

        except Exception as e:
            return {'success': False, 'message': str(e)}

    def track_delivery(self, order_id: str) -> Dict[str, Any]:
        """Track delivery status"""
        try:
            delivery = self.db.get_delivery_by_order(order_id)
            if not delivery:
                return {'success': False, 'message': 'No delivery found'}

            provider_name = delivery.get('provider', '').lower()
            delivery_id = delivery.get('delivery_id')

            delivery_provider = DeliveryAdapterFactory.get_provider(provider_name)
            track_result = delivery_provider.track_delivery(delivery_id)

            # Merge with stored data
            return {
                'success': True,
                'provider': delivery['provider'],
                'delivery_id': delivery_id,
                'tracking_url': delivery.get('tracking_url', ''),
                **track_result
            }

        except Exception as e:
            return {'success': False, 'message': str(e)}

    def get_delivery_fee(self, provider: str, pickup: Dict, dropoff: Dict) -> float:
        """Estimate delivery fee for a provider"""
        try:
            delivery_provider = DeliveryAdapterFactory.get_provider(provider)
            result = delivery_provider.estimate_price(pickup, dropoff)
            return result.get('fee', 50)
        except Exception:
            return 50


class DeliveryUI:
    """UI components for delivery selection"""

    def __init__(self, db: Database = None):
        self.db = db or Database()
        self.manager = DeliveryManager(self.db)

    def render_provider_selection(self) -> str:
        """
        Render delivery provider selection

        Returns:
            Selected provider name
        """
        st.subheader("Select Delivery Partner")

        providers = DeliveryAdapterFactory.get_available_providers()
        provider_info = {p: DeliveryAdapterFactory.get_provider_info(p) for p in providers}

        cols = st.columns(len(providers))

        selected = st.session_state.get('selected_provider', None)

        for idx, (provider_name, info) in enumerate(provider_info.items()):
            with cols[idx]:
                button_type = "primary" if selected == provider_name else "secondary"
                if st.button(
                    f"{info['logo']} {info['name']}",
                    use_container_width=True,
                    type=button_type,
                    key=f"provider_{provider_name}"
                ):
                    st.session_state['selected_provider'] = provider_name
                    selected = provider_name

        return selected

    def render_delivery_tracking(self, order_id: str):
        """Render delivery tracking UI"""
        st.subheader("🚚 Track Your Delivery")

        delivery = self.db.get_delivery_by_order(order_id)

        if not delivery:
            st.info("Delivery information not available")
            return

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown(f"""
            **Delivery Partner:** {delivery.get('provider', 'N/A')}
            **Driver:** {delivery.get('driver_name', 'Assigning...')}
            **Phone:** {delivery.get('driver_phone', 'N/A')}
            **ETA:** {delivery.get('estimated_time', 'Calculating...')}
            """)

            if delivery.get('tracking_url'):
                st.link_button("Track Live", delivery['tracking_url'])

        with col2:
            # Track delivery
            if st.button("Refresh Status", use_container_width=True):
                track_result = self.manager.track_delivery(order_id)
                if track_result.get('success'):
                    st.info(f"Status: {track_result.get('status', 'Unknown')}")

    def estimate_delivery_fee(self, delivery_address: str, pincode: str) -> float:
        """Get estimated delivery fee"""
        # Get business settings
        delivery_charges = float(self.db.get_setting('delivery_charges') or 30)
        free_delivery_above = float(self.db.get_setting('free_delivery_above') or 500)

        return delivery_charges


# Initialize delivery UI
delivery_ui = DeliveryUI()
