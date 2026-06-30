import { Link, useLocation } from 'react-router-dom'
import { useApp } from '../context/AppContext'
import {
  Home,
  UtensilsCrossed,
  ShoppingCart,
  MapPin,
  Phone,
  Settings,
  Sun,
  Moon,
  Clock
} from 'lucide-react'
import { useState } from 'react'

const navItems = [
  { path: '/', label: 'Home', icon: Home },
  { path: '/menu', label: 'Menu', icon: UtensilsCrossed },
  { path: '/cart', label: 'Cart', icon: ShoppingCart },
  { path: '/track-order', label: 'Track Order', icon: MapPin },
  { path: '/contact', label: 'Contact', icon: Phone },
]

function Layout({ children }) {
  const { cartCount, settings, loading } = useApp()
  const location = useLocation()
  const [darkMode, setDarkMode] = useState(false)

  const toggleDarkMode = () => {
    setDarkMode(!darkMode)
    document.documentElement.classList.toggle('dark')
  }

  const getBusinessStatus = () => {
    const opening = settings.opening_time || '09:00'
    const closing = settings.closing_time || '22:00'
    const now = new Date()
    const [openH, openM] = opening.split(':').map(Number)
    const [closeH, closeM] = closing.split(':').map(Number)
    const openTime = new Date(now)
    openTime.setHours(openH, openM, 0)
    const closeTime = new Date(now)
    closeTime.setHours(closeH, closeM, 0)

    if (now >= openTime && now <= closeTime) {
      return { isOpen: true, message: `Open until ${formatTime(closing)}` }
    } else if (now < openTime) {
      return { isOpen: false, message: `Opens at ${formatTime(opening)}` }
    }
    return { isOpen: false, message: `Closed. Opens at ${formatTime(opening)}` }
  }

  const formatTime = (time) => {
    const [h, m] = time.split(':').map(Number)
    const ampm = h >= 12 ? 'PM' : 'AM'
    const hour = h % 12 || 12
    return `${hour}:${m.toString().padStart(2, '0')} ${ampm}`
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  const status = getBusinessStatus()

  return (
    <div className={`min-h-screen bg-gray-50 ${darkMode ? 'dark' : ''}`}>
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 bg-white border-r border-gray-200 shadow-sm z-40">
        {/* Logo */}
        <div className="p-6 border-b border-gray-100">
          <h1 className="text-xl font-bold text-primary-500 flex items-center gap-2">
            <UtensilsCrossed className="w-6 h-6" />
            {settings.business_name || 'Home Kitchen'}
          </h1>
          <p className="text-sm text-gray-500 mt-1">Home Food Delivery</p>
        </div>

        {/* Navigation */}
        <nav className="p-4">
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center gap-3 px-4 py-3 rounded-xl mb-2 transition-all duration-200 ${
                  isActive
                    ? 'bg-primary-500 text-white shadow-md'
                    : 'text-gray-600 hover:bg-primary-50 hover:text-primary-500'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span className="font-medium">{item.label}</span>
                {item.label === 'Cart' && cartCount > 0 && (
                  <span className={`ml-auto px-2 py-0.5 rounded-full text-xs font-semibold ${
                    isActive ? 'bg-white text-primary-500' : 'bg-primary-500 text-white'
                  }`}>
                    {cartCount}
                  </span>
                )}
              </Link>
            )
          })}
        </nav>

        {/* Cart Summary */}
        {cartCount > 0 && (
          <div className="mx-4 mb-4 p-4 bg-gradient-to-r from-primary-500 to-primary-600 rounded-xl text-white">
            <p className="text-sm opacity-90">Items in Cart</p>
            <p className="text-2xl font-bold">{cartCount}</p>
          </div>
        )}

        {/* Business Hours */}
        <div className={`mx-4 p-3 rounded-xl border-l-4 ${
          status.isOpen ? 'bg-green-50 border-green-500' : 'bg-red-50 border-red-500'
        }`}>
          <div className="flex items-center gap-2">
            <Clock className={`w-4 h-4 ${status.isOpen ? 'text-green-500' : 'text-red-500'}`} />
            <span className={`text-sm ${status.isOpen ? 'text-green-700' : 'text-red-700'}`}>
              {status.message}
            </span>
          </div>
        </div>

        {/* Theme Toggle */}
        <div className="absolute bottom-20 left-0 right-0 px-4">
          <div className="flex items-center justify-between p-3 bg-gray-100 rounded-xl">
            <span className="text-sm text-gray-600">Theme</span>
            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-lg hover:bg-gray-200 transition-colors"
            >
              {darkMode ? <Sun className="w-5 h-5 text-yellow-500" /> : <Moon className="w-5 h-5 text-gray-500" />}
            </button>
          </div>
        </div>

        {/* Admin Link */}
        <div className="absolute bottom-4 left-0 right-0 px-4">
          <Link
            to="/admin"
            className="flex items-center gap-3 px-4 py-3 rounded-xl text-gray-500 hover:bg-gray-100 transition-colors"
          >
            <Settings className="w-5 h-5" />
            <span className="text-sm font-medium">Admin Panel</span>
          </Link>
        </div>
      </aside>

      {/* Main Content */}
      <main className="ml-64 min-h-screen">
        {children}
      </main>
    </div>
  )
}

export default Layout
