import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { supabase } from '../lib/supabase'
import {
  UtensilsCrossed, Package, Users, IndianRupee, Settings, LogOut,
  TrendingUp, Clock, CheckCircle, XCircle, Plus, Edit, Trash2, Search, Save
} from 'lucide-react'

function Admin() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [loginForm, setLoginForm] = useState({ username: '', password: '' })
  const [loginError, setLoginError] = useState('')
  const [activeTab, setActiveTab] = useState('dashboard')
  const [stats, setStats] = useState({})
  const [orders, setOrders] = useState([])
  const [foods, setFoods] = useState([])
  const [settingsData, setSettingsData] = useState({})
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    const auth = sessionStorage.getItem('admin_auth')
    if (auth === 'true') {
      setIsAuthenticated(true)
      loadDashboardData()
    }
  }, [])

  useEffect(() => {
    if (activeTab === 'dashboard') loadDashboardData()
    else if (activeTab === 'orders') loadOrders()
    else if (activeTab === 'foods') loadFoods()
    else if (activeTab === 'settings') loadSettings()
  }, [activeTab])

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoginError('')
    setLoading(true)

    try {
      const { data, error } = await supabase
        .from('settings')
        .select('setting_value')
        .in('setting_key', ['admin_username', 'admin_password'])
        .then(res => {
          const map = {}
          res.data?.forEach(item => {
            map[item.setting_key] = item.setting_value
          })
          return map
        })

      const { admin_username, admin_password } = data

      if (loginForm.username === (admin_username || 'admin') &&
          loginForm.password === (admin_password || 'admin123')) {
        setIsAuthenticated(true)
        sessionStorage.setItem('admin_auth', 'true')
        loadDashboardData()
      } else {
        setLoginError('Invalid credentials')
      }
    } catch (err) {
      console.error(err)
      setLoginError('Login failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    setIsAuthenticated(false)
    sessionStorage.removeItem('admin_auth')
  }

  const loadDashboardData = async () => {
    setLoading(true)
    try {
      // Get订单counts and revenue
      const [ordersRes, foodsRes] = await Promise.all([
        supabase.from('orders').select('*'),
        supabase.from('foods').select('*')
      ])

      const allOrders = ordersRes.data || []
      const allFoods = foodsRes.data || []

      const today = new Date().toISOString().slice(0, 10)
      const todayOrders = allOrders.filter(o => o.created_at?.slice(0, 10) === today)
      const todayRevenue = todayOrders.reduce((sum, o) => sum + (o.payment_status === 'Completed' ? o.grand_total : 0), 0)
      const pendingOrders = allOrders.filter(o => ['Order Received', 'Preparing', 'Ready'].includes(o.order_status)).length

      setStats({
        todayOrders: todayOrders.length,
        todayRevenue,
        pendingOrders,
        totalFoods: allFoods.filter(f => f.availability).length,
        deliveredToday: todayOrders.filter(o => o.order_status === 'Delivered').length
      })
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const loadOrders = async () => {
    setLoading(true)
    try {
      const { data } = await supabase
        .from('orders')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(50)
      setOrders(data || [])
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const loadFoods = async () => {
    setLoading(true)
    try {
      const { data } = await supabase.from('foods').select('*').order('name')
      setFoods(data || [])
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const loadSettings = async () => {
    setLoading(true)
    try {
      const { data } = await supabase.from('settings').select('*')
      const map = {}
      data?.forEach(item => {
        map[item.setting_key] = item.setting_value
      })
      setSettingsData(map)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const updateOrderStatus = async (orderId, status) => {
    try {
      await supabase
        .from('orders')
        .update({ order_status: status, updated_at: new Date().toISOString() })
        .eq('order_id', orderId)
      loadOrders()
    } catch (err) {
      console.error(err)
    }
  }

  const updateFoodAvailability = async (foodId, available) => {
    try {
      await supabase
        .from('foods')
        .update({ availability: available })
        .eq('id', foodId)
      loadFoods()
    } catch (err) {
      console.error(err)
    }
  }

  const handleSettingsSave = async () => {
    try {
      const updates = Object.entries(settingsData).map(([key, value]) => ({
        setting_key: key,
        setting_value: value,
        updated_at: new Date().toISOString()
      }))

      for (const item of updates) {
        await supabase
          .from('settings')
          .update({ setting_value: item.setting_value, updated_at: item.updated_at })
          .eq('setting_key', item.setting_key)
      }

      alert('Settings saved successfully!')
    } catch (err) {
      console.error(err)
      alert('Failed to save settings')
    }
  }

  // Login Screen
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center p-4">
        <div className="bg-white rounded-2xl shadow-xl p-8 w-full max-w-md">
          <div className="text-center mb-8">
            <UtensilsCrossed className="w-12 h-12 text-primary-500 mx-auto mb-4" />
            <h1 className="text-2xl font-bold text-gray-800">Admin Panel</h1>
            <p className="text-gray-500">Home Kitchen Management</p>
          </div>

          <form onSubmit={handleLogin} className="space-y-4">
            {loginError && (
              <div className="p-3 bg-red-50 text-red-600 rounded-lg text-sm">
                {loginError}
              </div>
            )}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Username</label>
              <input
                type="text"
                required
                value={loginForm.username}
                onChange={(e) => setLoginForm({ ...loginForm, username: e.target.value })}
                className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
                placeholder="Enter username"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
              <input
                type="password"
                required
                value={loginForm.password}
                onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
                placeholder="Enter password"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-primary-500 text-white rounded-xl font-medium hover:bg-primary-600 disabled:bg-gray-300 transition-colors"
            >
              {loading ? 'Logging in...' : 'Login'}
            </button>
          </form>

          <div className="mt-6 text-center">
            <Link to="/" className="text-primary-500 hover:underline text-sm">
              Back to Store
            </Link>
          </div>
        </div>
      </div>
    )
  }

  // Admin Dashboard
  return (
    <div className="min-h-screen bg-gray-100">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 bg-white border-r border-gray-200 z-50">
        <div className="p-6 border-b border-gray-100">
          <h1 className="text-xl font-bold text-primary-500 flex items-center gap-2">
            <UtensilsCrossed className="w-6 h-6" />
            Admin Panel
          </h1>
        </div>

        <nav className="p-4 space-y-1">
          {[
            { id: 'dashboard', icon: TrendingUp, label: 'Dashboard' },
            { id: 'orders', icon: Package, label: 'Orders' },
            { id: 'foods', icon: UtensilsCrossed, label: 'Foods' },
            { id: 'settings', icon: Settings, label: 'Settings' },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-colors ${
                activeTab === item.id
                  ? 'bg-primary-500 text-white'
                  : 'text-gray-600 hover:bg-gray-100'
              }`}
            >
              <item.icon className="w-5 h-5" />
              <span className="font-medium">{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-100 space-y-2">
          <Link
            to="/"
            className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-primary-500 transition-colors"
          >
            <UtensilsCrossed className="w-5 h-5" />
            <span>View Store</span>
          </Link>
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-2 px-4 py-2 text-red-500 hover:bg-red-50 rounded-lg transition-colors"
          >
            <LogOut className="w-5 h-5" />
            <span>Logout</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="ml-64 p-8">
        {activeTab === 'dashboard' && (
          <DashboardTab stats={stats} loading={loading} />
        )}
        {activeTab === 'orders' && (
          <OrdersTab orders={orders} loading={loading} onUpdateStatus={updateOrderStatus} />
        )}
        {activeTab === 'foods' && (
          <FoodsTab foods={foods} loading={loading} onToggleAvailability={updateFoodAvailability} />
        )}
        {activeTab === 'settings' && (
          <SettingsTab settings={settingsData} onChange={setSettingsData} onSave={handleSettingsSave} loading={loading} />
        )}
      </main>
    </div>
  )
}

function DashboardTab({ stats, loading }) {
  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Dashboard</h2>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <StatCard icon={Package} label="Today's Orders" value={stats.todayOrders || 0} color="primary" />
        <StatCard icon={IndianRupee} label="Today's Revenue" value={`₹${(stats.todayRevenue || 0).toFixed(0)}`} color="green" />
        <StatCard icon={Clock} label="Pending Orders" value={stats.pendingOrders || 0} color="orange" />
        <StatCard icon={UtensilsCrossed} label="Available Items" value={stats.totalFoods || 0} color="blue" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl p-6 border border-gray-100">
          <h3 className="font-semibold text-gray-800 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button className="w-full px-4 py-3 bg-primary-50 text-primary-600 rounded-xl hover:bg-primary-100 transition-colors text-left">
              + Add New Food Item
            </button>
            <button className="w-full px-4 py-3 bg-blue-50 text-blue-600 rounded-xl hover:bg-blue-100 transition-colors text-left">
              View Today's Orders
            </button>
            <button className="w-full px-4 py-3 bg-green-50 text-green-600 rounded-xl hover:bg-green-100 transition-colors text-left">
              Update Business Settings
            </button>
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 border border-gray-100">
          <h3 className="font-semibold text-gray-800 mb-4">Delivery Status</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Delivered Today</span>
              <span className="text-2xl font-bold text-green-500">{stats.deliveredToday || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Pending</span>
              <span className="text-2xl font-bold text-orange-500">{stats.pendingOrders || 0}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon: Icon, label, value, color }) {
  const colors = {
    primary: 'bg-primary-100 text-primary-500',
    green: 'bg-green-100 text-green-500',
    orange: 'bg-orange-100 text-orange-500',
    blue: 'bg-blue-100 text-blue-500'
  }

  return (
    <div className="bg-white rounded-2xl p-6 border border-gray-100">
      <div className={`w-12 h-12 ${colors[color]} rounded-xl flex items-center justify-center mb-4`}>
        <Icon className="w-6 h-6" />
      </div>
      <p className="text-gray-500 text-sm">{label}</p>
      <p className="text-2xl font-bold text-gray-800">{value}</p>
    </div>
  )
}

function OrdersTab({ orders, loading, onUpdateStatus }) {
  const [filter, setFilter] = useState('All')

  const filteredOrders = filter === 'All' ? orders : orders.filter(o => o.order_status === filter)

  const statusColors = {
    'Order Received': 'bg-blue-100 text-blue-700',
    'Preparing': 'bg-orange-100 text-orange-700',
    'Ready': 'bg-purple-100 text-purple-700',
    'Out for Delivery': 'bg-indigo-100 text-indigo-700',
    'Delivered': 'bg-green-100 text-green-700',
    'Cancelled': 'bg-red-100 text-red-700'
  }

  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Orders</h2>

      <div className="flex gap-2 mb-6">
        {['All', 'Order Received', 'Preparing', 'Ready', 'Out for Delivery', 'Delivered'].map((status) => (
          <button
            key={status}
            onClick={() => setFilter(status)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              filter === status ? 'bg-primary-500 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            {status}
          </button>
        ))}
      </div>

      <div className="bg-white rounded-2xl border border-gray-100 overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 border-b border-gray-100">
            <tr>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Order ID</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Customer</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Amount</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Status</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredOrders.map((order) => (
              <tr key={order.id} className="border-b border-gray-50 hover:bg-gray-50">
                <td className="px-6 py-4 text-sm text-gray-800">{order.order_id}</td>
                <td className="px-6 py-4">
                  <p className="font-medium text-gray-800">{order.customer_name}</p>
                  <p className="text-sm text-gray-500">{order.customer_phone}</p>
                </td>
                <td className="px-6 py-4 font-medium text-gray-800">₹{order.grand_total?.toFixed(0)}</td>
                <td className="px-6 py-4">
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${statusColors[order.order_status] || 'bg-gray-100 text-gray-700'}`}>
                    {order.order_status}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <select
                    value={order.order_status}
                    onChange={(e) => onUpdateStatus(order.order_id, e.target.value)}
                    className="px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:border-primary-500"
                  >
                    {['Order Received', 'Preparing', 'Ready', 'Out for Delivery', 'Delivered', 'Cancelled'].map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function FoodsTab({ foods, loading, onToggleAvailability }) {
  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-800">Foods</h2>
        <button className="px-4 py-2 bg-primary-500 text-white rounded-xl font-medium hover:bg-primary-600 transition-colors flex items-center gap-2">
          <Plus className="w-5 h-5" /> Add Food
        </button>
      </div>

      <div className="bg-white rounded-2xl border border-gray-100 overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 border-b border-gray-100">
            <tr>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Name</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Category</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Price</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Stock</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Status</th>
              <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Actions</th>
            </tr>
          </thead>
          <tbody>
            {foods.map((food) => (
              <tr key={food.id} className="border-b border-gray-50 hover:bg-gray-50">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <img src={food.image_url || 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?w=100'} alt={food.name} className="w-10 h-10 rounded-lg object-cover" />
                    <div>
                      <p className="font-medium text-gray-800">{food.name}</p>
                      <p className="text-sm text-gray-500">{food.food_type === 'Veg' ? '🥗 Veg' : '🍗 Non-Veg'}</p>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 text-gray-600">{food.category}</td>
                <td className="px-6 py-4">
                  <span className="font-medium text-gray-800">₹{food.price?.toFixed(0)}</span>
                  {food.offer_price > 0 && <span className="text-sm text-green-600 ml-1">({food.offer_price} offer)</span>}
                </td>
                <td className="px-6 py-4 text-gray-600">{food.quantity_available}</td>
                <td className="px-6 py-4">
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                    food.availability ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                  }`}>
                    {food.availability ? 'Available' : 'Unavailable'}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <button
                    onClick={() => onToggleAvailability(food.id, !food.availability)}
                    className="text-primary-500 hover:text-primary-600 mr-3"
                  >
                    {food.availability ? 'Disable' : 'Enable'}
                  </button>
                  <button className="text-gray-400 hover:text-gray-600 mr-2">
                    <Edit className="w-4 h-4" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function SettingsTab({ settings, onChange, onSave, loading }) {
  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Settings</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl p-6 border border-gray-100">
          <h3 className="font-semibold text-gray-800 mb-4">Business Information</h3>
          <div className="space-y-4">
            <InputField label="Business Name" value={settings.business_name || ''} onChange={(v) => onChange({ ...settings, business_name: v })} />
            <InputField label="Tagline" value={settings.business_tagline || ''} onChange={(v) => onChange({ ...settings, business_tagline: v })} />
            <InputField label="Phone" value={settings.phone_number || ''} onChange={(v) => onChange({ ...settings, phone_number: v })} />
            <InputField label="WhatsApp" value={settings.whatsapp_number || ''} onChange={(v) => onChange({ ...settings, whatsapp_number: v })} />
            <InputField label="Email" value={settings.business_email || ''} onChange={(v) => onChange({ ...settings, business_email: v })} />
            <InputField label="Address" value={settings.business_address || ''} onChange={(v) => onChange({ ...settings, business_address: v })} textarea />
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 border border-gray-100">
          <h3 className="font-semibold text-gray-800 mb-4">Delivery & Pricing</h3>
          <div className="space-y-4">
            <InputField label="Delivery Charges" value={settings.delivery_charges || ''} onChange={(v) => onChange({ ...settings, delivery_charges: v })} type="number" />
            <InputField label="Free Delivery Above" value={settings.free_delivery_above || ''} onChange={(v) => onChange({ ...settings, free_delivery_above: v })} type="number" />
            <InputField label="GST (%)" value={settings.gst_percentage || ''} onChange={(v) => onChange({ ...settings, gst_percentage: v })} type="number" />
            <InputField label="Opening Time" value={settings.opening_time || ''} onChange={(v) => onChange({ ...settings, opening_time: v })} type="time" />
            <InputField label="Closing Time" value={settings.closing_time || ''} onChange={(v) => onChange({ ...settings, closing_time: v })} type="time" />
            <InputField label="UPI ID" value={settings.upi_id || ''} onChange={(v) => onChange({ ...settings, upi_id: v })} />
          </div>
        </div>
      </div>

      <div className="mt-6 flex justify-end">
        <button
          onClick={onSave}
          className="px-6 py-3 bg-primary-500 text-white rounded-xl font-medium hover:bg-primary-600 transition-colors flex items-center gap-2"
        >
          <Save className="w-5 h-5" /> Save Settings
        </button>
      </div>
    </div>
  )
}

function InputField({ label, value, onChange, type = 'text', textarea = false }) {
  const Component = textarea ? 'textarea' : 'input'
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <Component
        type={textarea ? undefined : type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full px-4 py-2 rounded-lg border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
        rows={textarea ? 3 : undefined}
      />
    </div>
  )
}

export default Admin
