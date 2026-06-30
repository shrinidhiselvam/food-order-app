import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { supabase } from '../lib/supabase'
import { MapPin, Phone, Clock, ChefHat, Package, Truck, CheckCircle, XCircle, Search } from 'lucide-react'

const orderStatuses = [
  { status: 'Order Received', icon: Package, description: 'Your order has been received' },
  { status: 'Preparing', icon: ChefHat, description: 'Chef is preparing your food' },
  { status: 'Ready', icon: Package, description: 'Food is ready for pickup' },
  { status: 'Out for Delivery', icon: Truck, description: 'On the way to you' },
  { status: 'Delivered', icon: CheckCircle, description: 'Enjoy your meal!' }
]

function TrackOrder() {
  const { orderId } = useParams()
  const [order, setOrder] = useState(null)
  const [items, setItems] = useState([])
  const [searchId, setSearchId] = useState('')
  const [loading, setLoading] = useState(true)
  const [notFound, setNotFound] = useState(false)

  useEffect(() => {
    if (orderId) {
      loadOrder(orderId)
    } else {
      setLoading(false)
    }
  }, [orderId])

  const loadOrder = async (id) => {
    setLoading(true)
    setNotFound(false)
    try {
      const { data: orderData, error } = await supabase
        .from('orders')
        .select('*')
        .eq('order_id', id)
        .single()

      if (error || !orderData) {
        setNotFound(true)
        return
      }

      setOrder(orderData)

      // Load order items
      const { data: itemsData } = await supabase
        .from('order_items')
        .select('*')
        .eq('order_id', orderData.id)

      if (itemsData) {
        setItems(itemsData)
      }
    } catch (err) {
      console.error('Error loading order:', err)
      setNotFound(true)
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e) => {
    e.preventDefault()
    if (searchId.trim()) {
      loadOrder(searchId.trim())
    }
  }

  const getStatusIndex = (status) => {
    return orderStatuses.findIndex(s => s.status === status)
  }

  const formatDateTime = (dateStr) => {
    const date = new Date(dateStr)
    return date.toLocaleString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  // Search form if no order ID provided
  if (!order) {
    return (
      <div className="min-h-screen px-8 py-12">
        <div className="max-w-md mx-auto text-center">
          <MapPin className="w-16 h-16 text-primary-500 mx-auto mb-4" />
          <h1 className="text-3xl font-bold text-gray-800 mb-2">Track Your Order</h1>
          <p className="text-gray-500 mb-8">Enter your order ID to track the status</p>

          {notFound && (
            <div className="mb-6 p-4 bg-red-50 rounded-xl text-red-600">
              Order not found. Please check your order ID.
            </div>
          )}

          <form onSubmit={handleSearch} className="flex gap-3">
            <input
              type="text"
              value={searchId}
              onChange={(e) => setSearchId(e.target.value)}
              placeholder="Enter Order ID (e.g., ORD20240101ABC123)"
              className="flex-1 px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
            />
            <button
              type="submit"
              className="px-6 py-3 bg-primary-500 text-white rounded-xl font-medium hover:bg-primary-600 transition-colors"
            >
              <Search className="w-5 h-5" />
            </button>
          </form>

          <p className="text-sm text-gray-400 mt-4">
            Check your email or SMS for the order ID
          </p>
        </div>
      </div>
    )
  }

  const currentStatusIndex = getStatusIndex(order.order_status)

  return (
    <div className="min-h-screen px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-2">Track Order</h1>
      <p className="text-gray-500 mb-8">Order ID: {order.order_id}</p>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Order Status Timeline */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-2xl p-6 border border-gray-100">
            <h3 className="text-lg font-bold text-gray-800 mb-6">Order Status</h3>

            <div className="space-y-0">
              {orderStatuses.map((status, index) => {
                const Icon = status.icon
                const isCompleted = index <= currentStatusIndex
                const isCurrent = index === currentStatusIndex
                const isCancelled = order.order_status === 'Cancelled' || order.order_status === 'Rejected'

                return (
                  <div key={status.status} className="flex gap-4">
                    <div className="relative">
                      <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
                        isCompleted && !isCancelled
                          ? isCurrent ? 'bg-primary-500 text-white' : 'bg-green-500 text-white'
                          : 'bg-gray-100 text-gray-400'
                      }`}>
                        {isCancelled && index >= currentStatusIndex ? (
                          <XCircle className="w-6 h-6 text-red-500" />
                        ) : (
                          <Icon className="w-6 h-6" />
                        )}
                      </div>
                      {index < orderStatuses.length - 1 && (
                        <div className={`absolute left-6 top-12 w-0.5 h-16 ${
                          index < currentStatusIndex ? 'bg-green-500' : 'bg-gray-200'
                        }`} />
                      )}
                    </div>
                    <div className="pt-2 pb-8">
                      <p className={`font-semibold ${
                        isCurrent ? 'text-primary-500' : isCompleted ? 'text-green-600' : 'text-gray-400'
                      }`}>
                        {status.status}
                      </p>
                      <p className="text-sm text-gray-500">{status.description}</p>
                      {isCurrent && (
                        <p className="text-xs text-gray-400 mt-1">
                          Updated: {formatDateTime(order.updated_at)}
                        </p>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>

        {/* Order Details */}
        <div>
          <div className="bg-white rounded-2xl p-6 border border-gray-100 sticky top-8">
            <h3 className="text-lg font-bold text-gray-800 mb-4">Order Details</h3>

            {/* Customer Info */}
            <div className="space-y-3 mb-6">
              <div className="flex items-start gap-2">
                <Phone className="w-4 h-4 text-gray-400 mt-0.5" />
                <div>
                  <p className="font-medium text-gray-800">{order.customer_name}</p>
                  <p className="text-sm text-gray-500">{order.customer_phone}</p>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <MapPin className="w-4 h-4 text-gray-400 mt-0.5" />
                <p className="text-sm text-gray-600">
                  {order.delivery_address}
                  {order.landmark && `, ${order.landmark}`}
                  {order.pincode && ` - ${order.pincode}`}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-gray-400" />
                <p className="text-sm text-gray-500">{formatDateTime(order.created_at)}</p>
              </div>
            </div>

            {/* Order Items */}
            <div className="border-t border-gray-100 pt-4 mb-4">
              <p className="text-sm font-medium text-gray-600 mb-2">Items</p>
              {items.map((item) => (
                <div key={item.id} className="flex justify-between py-1">
                  <span className="text-sm text-gray-600">{item.food_name} x {item.quantity}</span>
                  <span className="text-sm text-gray-800">₹{(item.price * item.quantity).toFixed(0)}</span>
                </div>
              ))}
            </div>

            {/* Payment */}
            <div className="border-t border-gray-100 pt-4 mb-4">
              <div className="flex justify-between py-1">
                <span className="text-sm text-gray-500">Payment</span>
                <span className="text-sm font-medium text-gray-800">{order.payment_method}</span>
              </div>
              <div className="flex justify-between py-1">
                <span className="text-sm text-gray-500">Payment Status</span>
                <span className={`text-sm font-medium ${
                  order.payment_status === 'Completed' ? 'text-green-600' : 'text-yellow-600'
                }`}>
                  {order.payment_status}
                </span>
              </div>
            </div>

            {/* Total */}
            <div className="border-t border-gray-100 pt-4">
              <div className="flex justify-between">
                <span className="font-bold text-gray-800">Total</span>
                <span className="font-bold text-primary-500 text-xl">₹{order.grand_total.toFixed(0)}</span>
              </div>
            </div>

            <Link
              to="/menu"
              className="block w-full mt-6 py-3 bg-primary-500 text-white text-center rounded-xl font-medium hover:bg-primary-600 transition-colors"
            >
              Order Again
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}

export default TrackOrder
