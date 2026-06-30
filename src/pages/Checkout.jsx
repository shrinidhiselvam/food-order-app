import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useApp } from '../context/AppContext'
import { supabase } from '../lib/supabase'
import { IndianRupee, CreditCard, Banknote, Smartphone, CheckCircle, AlertCircle } from 'lucide-react'

function Checkout() {
  const navigate = useNavigate()
  const { cart, cartTotal, cartCount, customerInfo, setCustomerInfo, settings, clearCart } = useApp()
  const [loading, setLoading] = useState(false)
  const [paymentMethod, setPaymentMethod] = useState('COD')
  const [couponCode, setCouponCode] = useState('')
  const [appliedCoupon, setAppliedCoupon] = useState(null)
  const [couponError, setCouponError] = useState('')
  const [success, setSuccess] = useState(false)
  const [orderId, setOrderId] = useState('')

  const deliveryCharges = cartTotal >= (parseFloat(settings.free_delivery_above) || 500) ? 0 : (parseFloat(settings.delivery_charges) || 30)
  const gstPercentage = parseFloat(settings.gst_percentage) || 5

  let discount = 0
  if (appliedCoupon) {
    if (appliedCoupon.discount_type === 'percentage') {
      discount = cartTotal * (appliedCoupon.discount_value / 100)
      if (appliedCoupon.max_discount > 0) {
        discount = Math.min(discount, appliedCoupon.max_discount)
      }
    } else {
      discount = appliedCoupon.discount_value
    }
  }

  const discountedTotal = cartTotal - discount
  const gstAmount = discountedTotal * (gstPercentage / 100)
  const finalDeliveryCharges = discountedTotal >= (parseFloat(settings.free_delivery_above) || 500) ? 0 : deliveryCharges
  const grandTotal = discountedTotal + gstAmount + finalDeliveryCharges

  const handleApplyCoupon = async () => {
    if (!couponCode.trim()) return
    setCouponError('')

    try {
      const { data, error } = await supabase
        .from('coupons')
        .select('*')
        .eq('code', couponCode.toUpperCase())
        .eq('is_active', true)
        .single()

      if (error || !data) {
        setCouponError('Invalid coupon code')
        return
      }

      // Check usage limit
      if (data.usage_limit > 0 && data.used_count >= data.usage_limit) {
        setCouponError('Coupon usage limit exceeded')
        return
      }

      // Check minimum order
      if (data.min_order_amount > 0 && cartTotal < data.min_order_amount) {
        setCouponError(`Minimum order ₹${data.min_order_amount} required`)
        return
      }

      setAppliedCoupon(data)
      setCouponError('')
    } catch (err) {
      setCouponError('Invalid coupon code')
    }
  }

  const generateOrderId = () => {
    const date = new Date()
    const datePart = date.toISOString().slice(0, 10).replace(/-/g, '')
    const random = Math.random().toString(36).substring(2, 8).toUpperCase()
    return `ORD${datePart}${random}`
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (cart.length === 0) return

    setLoading(true)

    try {
      // First, create or get customer
      let customerId = null
      const { data: existingCustomer } = await supabase
        .from('customers')
        .select('id')
        .eq('phone', customerInfo.phone)
        .maybeSingle()

      if (existingCustomer) {
        customerId = existingCustomer.id
        await supabase
          .from('customers')
          .update({ name: customerInfo.name, email: customerInfo.email, address: customerInfo.address, landmark: customerInfo.landmark, pincode: customerInfo.pincode })
          .eq('id', customerId)
      } else {
        const { data: newCustomer, error: customerError } = await supabase
          .from('customers')
          .insert({
            name: customerInfo.name,
            phone: customerInfo.phone,
            email: customerInfo.email,
            address: customerInfo.address,
            landmark: customerInfo.landmark,
            pincode: customerInfo.pincode
          })
          .select('id')
          .single()

        if (!customerError) {
          customerId = newCustomer.id
        }
      }

      // Create order
      const newOrderId = generateOrderId()
      const { error: orderError } = await supabase
        .from('orders')
        .insert({
          order_id: newOrderId,
          customer_id: customerId,
          customer_name: customerInfo.name,
          customer_phone: customerInfo.phone,
          delivery_address: customerInfo.address,
          landmark: customerInfo.landmark,
          pincode: customerInfo.pincode,
          delivery_instructions: customerInfo.instructions || '',
          subtotal: cartTotal,
          gst: gstAmount,
          delivery_charges: finalDeliveryCharges,
          discount: discount,
          grand_total: grandTotal,
          payment_method: paymentMethod,
          coupon_code: appliedCoupon?.code || ''
        })

      if (orderError) throw orderError

      // Get the order ID
      const { data: orderData } = await supabase
        .from('orders')
        .select('id')
        .eq('order_id', newOrderId)
        .single()

      // Add order items
      if (orderData) {
        await supabase
          .from('order_items')
          .insert(cart.map(item => ({
            order_id: orderData.id,
            food_id: item.id,
            food_name: item.name,
            quantity: item.quantity,
            price: item.price
          })))
      }

      // Update coupon usage
      if (appliedCoupon) {
        await supabase
          .from('coupons')
          .update({ used_count: appliedCoupon.used_count + 1 })
          .eq('id', appliedCoupon.id)
      }

      setOrderId(newOrderId)
      setSuccess(true)
      clearCart()

      // Navigate to track order
      setTimeout(() => {
        navigate(`/track-order/${newOrderId}`)
      }, 2000)

    } catch (err) {
      console.error('Order error:', err)
      alert('Failed to place order. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-8">
        <CheckCircle className="w-20 h-20 text-green-500 mb-4" />
        <h2 className="text-2xl font-bold text-gray-800 mb-2">Order Placed Successfully!</h2>
        <p className="text-gray-500 mb-2">Order ID: {orderId}</p>
        <p className="text-gray-400 text-sm">Redirecting to order tracking...</p>
      </div>
    )
  }

  return (
    <div className="min-h-screen px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-8">Checkout</h1>

      <form onSubmit={handleSubmit} className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left Column - Customer Details */}
        <div className="space-y-6">
          {/* Delivery Details */}
          <div className="bg-white rounded-2xl p-6 border border-gray-100">
            <h3 className="text-lg font-bold text-gray-800 mb-4">Delivery Details</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
                <input
                  type="text"
                  required
                  value={customerInfo.name}
                  onChange={(e) => setCustomerInfo({ ...customerInfo, name: e.target.value })}
                  className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
                  placeholder="Enter your name"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Phone Number *</label>
                <input
                  type="tel"
                  required
                  value={customerInfo.phone}
                  onChange={(e) => setCustomerInfo({ ...customerInfo, phone: e.target.value })}
                  className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
                  placeholder="Enter phone number"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                <input
                  type="email"
                  value={customerInfo.email}
                  onChange={(e) => setCustomerInfo({ ...customerInfo, email: e.target.value })}
                  className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
                  placeholder="Enter email (optional)"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Delivery Address *</label>
                <textarea
                  required
                  value={customerInfo.address}
                  onChange={(e) => setCustomerInfo({ ...customerInfo, address: e.target.value })}
                  className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none resize-none"
                  rows={3}
                  placeholder="House/Flat No, Street, Area"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Landmark</label>
                  <input
                    type="text"
                    value={customerInfo.landmark}
                    onChange={(e) => setCustomerInfo({ ...customerInfo, landmark: e.target.value })}
                    className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
                    placeholder="Near..."
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Pincode *</label>
                  <input
                    type="text"
                    required
                    value={customerInfo.pincode}
                    onChange={(e) => setCustomerInfo({ ...customerInfo, pincode: e.target.value })}
                    className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none"
                    placeholder="Enter pincode"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Payment Method */}
          <div className="bg-white rounded-2xl p-6 border border-gray-100">
            <h3 className="text-lg font-bold text-gray-800 mb-4">Payment Method</h3>
            <div className="space-y-3">
              <label className={`flex items-center gap-4 p-4 rounded-xl border-2 cursor-pointer transition-all ${paymentMethod === 'COD' ? 'border-primary-500 bg-primary-50' : 'border-gray-200 hover:border-gray-300'}`}>
                <input
                  type="radio"
                  name="payment"
                  value="COD"
                  checked={paymentMethod === 'COD'}
                  onChange={() => setPaymentMethod('COD')}
                  className="sr-only"
                />
                <Banknote className={`w-6 h-6 ${paymentMethod === 'COD' ? 'text-primary-500' : 'text-gray-400'}`} />
                <div>
                  <p className="font-medium text-gray-800">Cash on Delivery</p>
                  <p className="text-sm text-gray-500">Pay when you receive</p>
                </div>
              </label>

              <label className={`flex items-center gap-4 p-4 rounded-xl border-2 cursor-pointer transition-all ${paymentMethod === 'UPI' ? 'border-primary-500 bg-primary-50' : 'border-gray-200 hover:border-gray-300'}`}>
                <input
                  type="radio"
                  name="payment"
                  value="UPI"
                  checked={paymentMethod === 'UPI'}
                  onChange={() => setPaymentMethod('UPI')}
                  className="sr-only"
                />
                <Smartphone className={`w-6 h-6 ${paymentMethod === 'UPI' ? 'text-primary-500' : 'text-gray-400'}`} />
                <div>
                  <p className="font-medium text-gray-800">UPI Payment</p>
                  <p className="text-sm text-gray-500">Pay using UPI apps</p>
                </div>
              </label>
            </div>
          </div>
        </div>

        {/* Right Column - Order Summary */}
        <div>
          <div className="bg-white rounded-2xl p-6 border border-gray-100 sticky top-8">
            <h3 className="text-lg font-bold text-gray-800 mb-4">Order Summary</h3>

            {/* Cart Items Preview */}
            <div className="max-h-40 overflow-y-auto mb-4">
              {cart.map((item) => (
                <div key={item.id} className="flex justify-between py-2 text-sm">
                  <span className="text-gray-600">{item.name} x {item.quantity}</span>
                  <span className="text-gray-800 font-medium">₹{(item.price * item.quantity).toFixed(0)}</span>
                </div>
              ))}
            </div>

            {/* Coupon */}
            <div className="mb-4">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={couponCode}
                  onChange={(e) => { setCouponCode(e.target.value); setCouponError(''); }}
                  className="flex-1 px-4 py-2 rounded-lg border border-gray-200 focus:border-primary-500 outline-none text-sm"
                  placeholder="Enter coupon code"
                />
                <button
                  type="button"
                  onClick={handleApplyCoupon}
                  className="px-4 py-2 bg-primary-100 text-primary-600 rounded-lg text-sm font-medium hover:bg-primary-200 transition-colors"
                >
                  Apply
                </button>
              </div>
              {couponError && (
                <p className="text-red-500 text-xs mt-1 flex items-center gap-1">
                  <AlertCircle className="w-3 h-3" /> {couponError}
                </p>
              )}
              {appliedCoupon && (
                <p className="text-green-600 text-xs mt-1">
                  Coupon {appliedCoupon.code} applied!
                </p>
              )}
            </div>

            {/* Totals */}
            <div className="space-y-3 border-t border-gray-100 pt-4">
              <div className="flex justify-between text-gray-600">
                <span>Subtotal ({cartCount} items)</span>
                <span className="text-gray-800 font-medium">₹{cartTotal.toFixed(0)}</span>
              </div>
              {discount > 0 && (
                <div className="flex justify-between text-green-600">
                  <span>Discount {appliedCoupon?.code && `(${appliedCoupon.code})`}</span>
                  <span>-₹{discount.toFixed(0)}</span>
                </div>
              )}
              <div className="flex justify-between text-gray-600">
                <span>GST ({gstPercentage}%)</span>
                <span className="text-gray-800 font-medium">₹{gstAmount.toFixed(0)}</span>
              </div>
              <div className="flex justify-between text-gray-600">
                <span>Delivery</span>
                <span className={finalDeliveryCharges === 0 ? 'text-green-600 font-medium' : 'text-gray-800 font-medium'}>
                  {finalDeliveryCharges === 0 ? 'FREE' : `₹${finalDeliveryCharges}`}
                </span>
              </div>
              <hr className="border-gray-100" />
              <div className="flex justify-between text-xl font-bold text-gray-800">
                <span>Total</span>
                <span className="text-primary-500">₹{grandTotal.toFixed(0)}</span>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading || cart.length === 0}
              className="w-full mt-6 py-4 bg-primary-500 text-white rounded-xl font-semibold hover:bg-primary-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
            >
              {loading ? 'Placing Order...' : `Place Order - ₹${grandTotal.toFixed(0)}`}
            </button>
          </div>
        </div>
      </form>
    </div>
  )
}

export default Checkout
