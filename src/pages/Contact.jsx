import { useApp } from '../context/AppContext'
import { Phone, Mail, MapPin, Clock, MessageCircle, Instagram, Facebook } from 'lucide-react'

function Contact() {
  const { settings } = useApp()

  const formatTime = (time) => {
    if (!time) return ''
    const [h, m] = time.split(':').map(Number)
    const ampm = h >= 12 ? 'PM' : 'AM'
    const hour = h % 12 || 12
    return `${hour}:${m.toString().padStart(2, '0')} ${ampm}`
  }

  return (
    <div className="min-h-screen px-8 py-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">Contact Us</h1>
          <p className="text-gray-500">We'd love to hear from you</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Contact Info */}
          <div className="space-y-6">
            {/* Phone */}
            <div className="bg-white rounded-2xl p-6 border border-gray-100 hover:shadow-md transition-shadow">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <Phone className="w-6 h-6 text-primary-500" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-800 mb-1">Call Us</h3>
                  <a href={`tel:${settings.phone_number}`} className="text-primary-500 hover:underline">
                    {settings.phone_number || '+91 9876543210'}
                  </a>
                </div>
              </div>
            </div>

            {/* WhatsApp */}
            {settings.whatsapp_number && (
              <div className="bg-white rounded-2xl p-6 border border-gray-100 hover:shadow-md transition-shadow">
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                    <MessageCircle className="w-6 h-6 text-green-500" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-800 mb-1">WhatsApp</h3>
                    <a
                      href={`https://wa.me/${settings.whatsapp_number.replace(/[^0-9]/g, '')}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-green-500 hover:underline"
                    >
                      {settings.whatsapp_number}
                    </a>
                  </div>
                </div>
              </div>
            )}

            {/* Email */}
            {settings.business_email && (
              <div className="bg-white rounded-2xl p-6 border border-gray-100 hover:shadow-md transition-shadow">
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
                    <Mail className="w-6 h-6 text-blue-500" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-800 mb-1">Email</h3>
                    <a href={`mailto:${settings.business_email}`} className="text-blue-500 hover:underline">
                      {settings.business_email}
                    </a>
                  </div>
                </div>
              </div>
            )}

            {/* Address */}
            <div className="bg-white rounded-2xl p-6 border border-gray-100 hover:shadow-md transition-shadow">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 bg-orange-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <MapPin className="w-6 h-6 text-orange-500" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-800 mb-1">Address</h3>
                  <p className="text-gray-600">
                    {settings.business_address || '123, Food Street, City Center'}
                  </p>
                </div>
              </div>
            </div>

            {/* Business Hours */}
            <div className="bg-white rounded-2xl p-6 border border-gray-100 hover:shadow-md transition-shadow">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <Clock className="w-6 h-6 text-purple-500" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-800 mb-1">Business Hours</h3>
                  <p className="text-gray-600">
                    {formatTime(settings.opening_time) || '9:00 AM'} - {formatTime(settings.closing_time) || '10:00 PM'}
                  </p>
                  <p className="text-gray-400 text-sm mt-1">Open all days</p>
                </div>
              </div>
            </div>
          </div>

          {/* Social & Map */}
          <div className="space-y-6">
            {/* Social Links */}
            <div className="bg-white rounded-2xl p-6 border border-gray-100">
              <h3 className="font-semibold text-gray-800 mb-4">Follow Us</h3>
              <div className="flex gap-4">
                {settings.instagram_link && (
                  <a
                    href={settings.instagram_link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center text-white hover:shadow-lg transition-shadow"
                  >
                    <Instagram className="w-6 h-6" />
                  </a>
                )}
                {settings.facebook_link && (
                  <a
                    href={settings.facebook_link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center text-white hover:shadow-lg transition-shadow"
                  >
                    <Facebook className="w-6 h-6" />
                  </a>
                )}
              </div>
            </div>

            {/* About */}
            <div className="bg-white rounded-2xl p-6 border border-gray-100">
              <h3 className="font-semibold text-gray-800 mb-3">About {settings.business_name || 'Home Kitchen'}</h3>
              <p className="text-gray-600 leading-relaxed">
                {settings.about_business || 'We serve authentic home-cooked meals prepared with love and fresh ingredients. Our kitchen brings back the nostalgic taste of traditional home cooking right to your doorstep.'}
              </p>
            </div>

            {/* Quick Order */}
            <div className="bg-gradient-to-r from-primary-500 to-primary-600 rounded-2xl p-6 text-white">
              <h3 className="font-bold text-xl mb-2">Ready to Order?</h3>
              <p className="opacity-90 mb-4">
                Browse our menu and enjoy delicious home-cooked meals
              </p>
              <a
                href="/menu"
                className="inline-block px-6 py-2 bg-white text-primary-500 rounded-lg font-medium hover:bg-gray-100 transition-colors"
              >
                View Menu
              </a>
            </div>

            {/* Delivery Areas */}
            {settings.delivery_areas && (
              <div className="bg-white rounded-2xl p-6 border border-gray-100">
                <h3 className="font-semibold text-gray-800 mb-3">Delivery Areas</h3>
                <div className="flex flex-wrap gap-2">
                  {settings.delivery_areas.split(',').map((area) => (
                    <span key={area} className="px-3 py-1 bg-gray-100 rounded-full text-sm text-gray-600">
                      {area.trim()}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Contact
